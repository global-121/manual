---
title: Program Team
hide:
  - toc
---

The **Program Team** is found in each of your active programs under **Settings** - **Users**. You can set up a different team per program. This page explains these actions:

- [View your program team](#view-your-program-team)
- [Set up your program team](#set-up-your-program-team)
- [Add a team member](#add-a-team-member)
- [Remove a team member](#remove-a-team-member)
- [Change assigned roles and permissions](#change-assigned-roles-and-permissions)
- [Assign access groups](#assign-access-groups)

!!! Important "Who can perform actions on this page ?"
    Program Admin and Program Team Manager can perform actions in this page. CVA Manager can view the program team. [Learn more about Roles & Permissions](../users/description-roles.md)

### View your program team

- Enter the desired program and **go to :material-cog-outline: Settings** page;
- In the settings menu, select **:octicons-people-24: Users** > **Program team**.

### Set up your program team

After creating the program, you must set up your program team.

- Enter the desired program and **go to :material-cog-outline: Settings** page;
- In the settings menu, select **Users** > **Program team**;
- On the right side of your screen, click **:material-plus: Add user to team**;
- A window opens, you can search for the user by typing their **email address** in the **Select a user** field;
- Can't find the user? Their user account needs to be created and [added to the 121 platform first.](../users/add-users.md);
- In the second field **Select role(s)**, you can now select and **assign one or more role(s)** from the dropdown;
- If scope is enabled in your program, fill in **Assign scope\***. Leave it empty to give the user access to all registrations;
- If access groups are set up in your program, select the user's [access group](#assign-access-groups). Leave the levels empty to give the user access to all registrations;
- Click **Add to team**.

![Program Team](../assets/img/settings-programteampng.png)

!!! Note
    You can add, remove, and edit users at any time while managing your program. The program's status and action history will remain unchanged, continuing to track users who made changes, even after they have been removed.

!!! warning "Review regularly your Team access"
    We recommend that the **Program Admin** reviews the program team on a regular basis to ensure that it is up to date and that only those who are working in the program have access. Any users who no longer work with the program or who have left the organization should be removed from the program team to ensure data protection.

### Add a team member

- Enter the desired program and **go to :material-cog-outline: Settings** page;
- In the settings menu, select **Users** > **Program team**;
- On the right side of your screen, click **:material-plus: Add user to team**;
- Select a user;
- Select the assigned role(s);
- If scope is enabled in your program, fill in **Assign scope\***. Leave it empty to give the user access to all registrations;
- If access groups are set up in your program, select the user's [access group](#assign-access-groups). Leave the levels empty to give the user access to all registrations;
- Click **Add to team**.

!!! Info "Users who are already team members"
    Users who are already part of the team are not shown in the **Select a user** list. If you want to update their role, check the section [Change assigned roles and permissions](#change-assigned-roles-and-permissions).

!!! warning "Users must be added to each individual program they are assigned to"
    Adding a user to the program team grants them access to this specific program, but it does not automatically assign them to ALL programs. Each user must be manually assigned to individual programs by the Program Admin or the Program Team Manager. Without program assignments, they may see a blank page upon login. Additionally, you can assign each user a specific role within the separate programs they are added to.

### Remove a team member

Team members should be removed from the program team if they no longer work with the program or they have left the organization to ensure data protection.

- Enter the desired program and **go to :material-cog-outline: Settings** page,
- In the settings menu, select **Users** > **Program team**,
- Click on the 3 dots **:material-dots-horizontal:**  on the right end of the user row,
- Select **Remove user** and confirm.

![Remove User](../assets/img/settings-programteamremove.png)

!!! Note
    A user was removed by mistake? Do not worry! The action history and logs remain unchanged. If you have the permission, you can add the user back to the team. If not, contact your Program Admin to help you.

### Change assigned roles and permissions

- Enter the desired program and **go to :material-cog-outline: Settings** page,
- In the settings menu, select **Users** > **Program team**,
- Click on the 3 dots **:material-dots-horizontal:**  on the right end of the user row,
- Select **Edit**
- In the **Select role(s)** field, **Select or deselect** the roles you want to assign to the user.
- If scope is enabled in your program, update **Assign scope\*** if needed.
- If access groups are set up in your program, update the [access group](#assign-access-groups) if needed.
- Click **Save changes** to confirm.

!!! Note
    You cannot change your own roles. Ask another Program Admin or Program Team Manager to do this.

![Edit User](../assets/img/settings-programteameditpng.png)

---

### Assign access groups

Access groups limit the registrations a team member can see and update. They are based on registration data with fixed answer options, for example region and district. A program can have up to four levels, from the broadest to the narrowest. The 121 support team sets up the access group levels of your program. <!-- VERIFY: who sets up the access group levels (the portal tooltip says "Access groups are defined in the Registration data section of settings", but the portal has no screen for this in v26.11-2) -->

When access groups are set up, the **Add user to team** and **Edit user** windows have an **Access group** section, with one field per level (**Level 1:**, **Level 2:**, ...).

- Open the **Add user to team** or **Edit user** window, as described above;
- Under **Access group**, select an option for **Level 1:**;
- Optionally, select an option for the next level. You can only select a level after you have selected the level above it;
- Click **Add to team** or **Save changes**.

![Edit user window with the access group Level 1 set to Molinos](../assets/img/settings-programteam-accessgroup.png)

A level that you leave empty means "All": the user has access to everything in the level above. For example, if you select Region A and leave the district level empty, the user has access to every district in Region A. If you leave all levels empty, the user has access to all registrations.

The program team table shows the access group of each team member in the **Access group** column. Team members with access to all registrations show **All**.

![Program team table with the Access group column](../assets/img/settings-programteam-accessgroupcolumn.png)

Users with an access group only see and update the registrations of their access group. The registration profile shows the **Access group** of each registration. On the **Files** tab of the Monitoring page, these users only see the files uploaded by users of their own access group or of a narrower one within it.

!!! Important "Rules for access groups"
    - Users with the Admin role always have access to all registrations. Their access group cannot be changed.
    - You cannot change your own access group. Ask another Program Admin or Program Team Manager to do this.
    - Approvers approve payments for the whole program, so they cannot have an access group. See [Payment approval](./payment-approval.md).

---

-8<- "docs/en/_snippets/contact-support.md"
