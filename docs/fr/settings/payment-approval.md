---
title: Approbation des paiements
hide:
  - toc
---

La page **Approbation des paiements** se trouve dans chacun de vos programmes actifs sous **Paramètres** - **Utilisateurs**. Vous pouvez configurer un processus d'approbation des paiements différent pour chaque programme.

!!! Important "Qui peut effectuer des actions sur cette page ?"
    L'administrateur du programme peut consulter, configurer et mettre à jour le processus d'approbation des paiements.

### Configurer l'approbation des paiements

Sur cette page, vous configurez un processus d'approbation pour les paiements du programme en sélectionnant un ou plusieurs utilisateurs à chaque étape. Un seul utilisateur doit approuver à chaque étape. Les étapes s'exécutent dans l'ordre en fonction des conditions de montant que vous définissez (du plus bas au plus élevé).

- Cliquez sur **:octicons-pencil-24: Modifier** en haut à droite ;
- Sélectionnez un ou plusieurs utilisateurs de l'équipe de votre programme qui doivent approuver **tous les paiements** ;

![Approbation des paiements](../assets/img/settings-paymentapproval1.png)

- Si vous souhaitez ajouter des utilisateur(s) pour approuver un montant minimum supérieur, sélectionnez **:material-plus: Ajouter une étape d'approbation**, choisissez l'utilisateur ou les utilisateurs puis ajoutez le montant de paiement minimum ;
- Si vous souhaitez ajouter d'autres utilisateur(s) pour un autre montant minimum, sélectionnez à nouveau **:material-plus: Ajouter une étape d'approbation**, choisissez le(s) utilisateur(s) et ajoutez le montant ;

![Approbation des paiements](../assets/img/settings-paymentapproval2.png)

- **:material-check: Sauvegardez** vos modifications.

!!! Important "Qui peut être approbateur ?"
    - Seuls les membres de l'équipe ayant un accès complet au programme (sans périmètre et sans [groupe d'accès](./programteam.md#attribuer-des-groupes-dacc%C3%A8s)) peuvent être sélectionnés comme approbateurs.
    - Vous ne pouvez pas vous sélectionner vous-même.
    - Chaque utilisateur ne peut figurer que dans une seule étape d'approbation.
    - L'approbation des paiements ne dépend pas du rôle de l'utilisateur, mais les approbateurs ont besoin d'un rôle qui leur permet d'ouvrir les paiements, par exemple le rôle **Approbateur**. Consultez [Rôles et permissions](../users/description-roles.md).

!!! Note
    Un scénario réel d'approbation des paiements pourrait être :

    - Le responsable financier doit approuver tous les paiements. Cet utilisateur est défini comme premier approbateur.
    - Le secrétaire général ou le responsable DM doit approuver tous les paiements supérieurs à 500 000 EUR. Ces utilisateurs sont définis comme deuxième approbateurs avec le même montant seuil.

### Mettre à jour l'approbation des paiements

Si vous souhaitez mettre à jour le processus d'approbation des paiements :

- Cliquez sur **:octicons-pencil-24: Modifier** en haut à droite ;
- Désélectionnez les utilisateurs que vous souhaitez supprimer de l'étape d'approbation et sélectionnez ceux que vous souhaitez ajouter ;
- Si vous souhaitez supprimer entièrement l'étape d'approbation, cliquez sur :material-trash-can-outline:.

![Approbation des paiements](../assets/img/settings-paymentapproval3.png)

---

-8<- "docs/fr/_snippets/contact-support.md"
