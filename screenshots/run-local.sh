#!/usr/bin/env bash
set -euo pipefail

tag=${1:-}
if [[ ! $tag =~ ^v[0-9]+\.[0-9]+-[0-9]+$ ]]; then
    echo "Usage: bash screenshots/run-local.sh vYY.MM-N [--prepare | --only NAME ...]" >&2
    exit 2
fi
shift
prepare=false
if [[ $# == 1 && $1 == --prepare ]]; then
    prepare=true
    shift
    if [[ -z ${SCREENSHOTS_PREBUILT_DIR:-} || -z ${SCREENSHOTS_PLATFORM_REPO:-} ]]; then
        echo "--prepare requires SCREENSHOTS_PREBUILT_DIR and SCREENSHOTS_PLATFORM_REPO." >&2
        exit 2
    fi
fi
selectors=("$@")
while (( $# )); do
    if [[ $1 != --only || -z ${2:-} || $2 == -* ]]; then
        echo "Expected --only NAME (repeatable)." >&2
        exit 2
    fi
    shift 2
done
if [[ -n ${LOKALISE_PROJECT_ID:-} && -n ${LOKALISE_API_TOKEN:-} ]]; then
    export NG_DOWNLOAD_TRANSLATIONS_AT_BUILD=true
else
    export NG_DOWNLOAD_TRANSLATIONS_AT_BUILD=false
    echo "No Lokalise credentials configured; French UI labels cannot be verified."
fi
docker info --format '{{.OSType}}' >/dev/null

cd "$(dirname "$0")/.."
manual=$PWD
tmp=$(mktemp -d)
platform=$tmp/platform
project=manual-screenshots-$(basename "$tmp" | tr '[:upper:]' '[:lower:]' | tr -cd '[:alnum:]')
compose=(
    docker compose --project-name "$project"
    --env-file "$platform/services/.env"
    -f "$platform/services/docker-compose.yml" -f "$manual/screenshots/local-compose.yml"
)
# Lokalise errors can contain the token, project ID or signed download URLs.
portal_logs() {
    local logs
    logs=$("${compose[@]}" logs --tail=80 portal 2>&1)
    [[ -z ${LOKALISE_API_TOKEN:-} ]] || logs=${logs//"$LOKALISE_API_TOKEN"/***}
    [[ -z ${LOKALISE_PROJECT_ID:-} ]] || logs=${logs//"$LOKALISE_PROJECT_ID"/***}
    sed -E 's#(https?://[^[:space:]?]+)\?[^[:space:]]*#\1?***#g' <<< "$logs"
}
started=false
cleanup() {
    local status=$?
    trap - EXIT
    if $started; then
        if (( status != 0 )); then
            "${compose[@]}" ps >&2 || true
            "${compose[@]}" logs --tail=80 121-service >&2 || true
            portal_logs >&2 || true
        fi
        if ! "${compose[@]}" down --volumes --rmi local; then
            echo "Cleanup failed for Compose project $project; checkout retained at $platform." >&2
            exit 1
        fi
    fi
    rm -rf -- "$platform"
    rmdir "$tmp"
    exit "$status"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

echo "Preparing 121 Platform $tag"
bundle=
if [[ -n ${SCREENSHOTS_PLATFORM_REPO:-} ]]; then
    if [[ -n ${SCREENSHOTS_PREBUILT_DIR:-} ]]; then
        commit=$(git --no-lazy-fetch -C "$SCREENSHOTS_PLATFORM_REPO" rev-parse "refs/tags/$tag^{commit}")
        bundle=$SCREENSHOTS_PREBUILT_DIR/$tag-$commit
    fi
    mkdir "$platform"
    if ! git --no-lazy-fetch -C "$SCREENSHOTS_PLATFORM_REPO" \
        archive "refs/tags/$tag" | tar -xf - -C "$platform"; then
        echo "Cannot export $tag from the provisioned 121 Platform repository." >&2
        exit 1
    fi
else
    git init --quiet "$platform"
    git -C "$platform" fetch --quiet --depth=1 \
        https://github.com/global-121/121-platform.git "refs/tags/$tag"
    git -C "$platform" checkout --quiet --detach FETCH_HEAD
fi
cp "$platform/services/.env.example" "$platform/services/.env"
cp "$platform/interfaces/portal/.env.example" "$platform/interfaces/portal/.env"
read -r node_version < "$platform/.node-version"
export SCREENSHOTS_NODE_VERSION=${node_version#v}
SCREENSHOTS_RESET_SECRET=$(openssl rand -hex 32)
export SCREENSHOTS_RESET_SECRET
export GLOBAL_121_VERSION=$tag

wait_for() {
    local service=$1 url=$2 seconds=$3 deadline=$((SECONDS + $3)) running
    while (( SECONDS < deadline )); do
        if curl --noproxy '*' --fail --silent --max-time 5 "$url" >/dev/null; then
            return
        fi
        running=$("${compose[@]}" ps --status running --services "$service")
        if [[ $running != "$service" ]]; then
            echo "$service exited before $url was ready." >&2
            return 1
        fi
        sleep 2
    done
    echo "Timed out after ${seconds}s waiting for $url" >&2
    return 1
}

portal=http://localhost:8088
portal_dir=$platform/interfaces/portal
translated=$NG_DOWNLOAD_TRANSLATIONS_AT_BUILD
started=true
if $prepare; then
    "${compose[@]}" build 121-service mock-service
    "${compose[@]}" up --detach --quiet-pull portal
    wait_for portal "$portal/en-GB/login" 600
    rm -rf -- "$bundle"
    mkdir -p "$bundle"
    api_image=$(docker image inspect --format '{{.Id}}' "$project-121-service")
    mock_image=$(docker image inspect --format '{{.Id}}' "$project-mock-service")
    docker image save "$api_image" "$mock_image" | gzip -1 > "$bundle/services.tar.gz"
    # The portal compiles against the API's types, so a rebuild needs its dependencies too.
    "${compose[@]}" exec -T portal tar -C /tmp/platform -cf - \
        interfaces/portal services/121-service/node_modules \
        | gzip -1 > "$bundle/portal.tar.gz"
    if $translated; then touch "$bundle/translated"; fi
    # Written last: marks the bundle as complete.
    printf '%s\n' "$api_image" "$mock_image" > "$bundle/images"
    exit 0
fi
build=--build
if [[ -n $bundle && -f $bundle/images ]]; then
    echo "Loading prepared 121 Platform build for $tag"
    mapfile -t images < "$bundle/images"
    docker image load --input "$bundle/services.tar.gz"
    docker image tag "${images[0]}" "$project-121-service"
    docker image tag "${images[1]}" "$project-mock-service"
    build=--no-build
    tar -xzf "$bundle/portal.tar.gz" -C "$platform"
    if [[ -f $bundle/translated ]]; then
        translated=true
    elif $translated; then
        echo "The prepared portal has no translations; rebuilding it with Lokalise."
        rm -rf -- "$portal_dir/www" "$portal_dir"/src/locale/messages.*.xlf
    fi
fi
"${compose[@]}" up --detach "$build" --quiet-pull --wait --wait-timeout 300 \
    121db 121-redis mailpit azurite mock-service 121-service
api=http://localhost:3000
"${compose[@]}" up --detach --quiet-pull portal

wait_for 121-service "$api/api/health/health" 120
# The small E2E seed creates the test users, including a separate payment approver.
curl --noproxy '*' --fail-with-body --silent --show-error --max-time 120 \
    --json "{\"secret\":\"$SCREENSHOTS_RESET_SECRET\"}" \
    "$api/api/scripts/reset?script=test-multiple&approverMode=demo"
echo
wait_for portal "$portal/en-GB/login" 300

if $translated; then
    mkdir -p screenshots/output
    "${compose[@]}" cp portal:/tmp/platform/interfaces/portal/src/locale/messages.fr.xlf \
        "screenshots/output/messages.$tag.fr.xlf"
fi

export NO_PROXY="localhost,127.0.0.1${NO_PROXY:+,$NO_PROXY}"
export no_proxy=$NO_PROXY
SCREENSHOTS_IGNORE_HTTPS_ERRORS=0 \
    USERNAME_121=admin@example.org PASSWORD_121=password \
    APPROVER_USERNAME_121=approver@example.org APPROVER_PASSWORD_121=password \
    uv run --locked --group screenshots python -m screenshots \
    --portal-url "$portal" --api-url "$api" --seed --local-fixture "${selectors[@]}"
