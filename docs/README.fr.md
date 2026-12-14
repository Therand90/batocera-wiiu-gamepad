# Batocera Wii U GamePad — Documentation française

[English README](../README.md)

Transformez un téléphone ou une tablette Android en second écran Wii U GamePad pour Cemu, avec tactile direct, audio séparé et streaming automatique via Sunshine/Moonlight.

> **Préparation de la v0.4.0 :** le paquet complet rc.6 a été testé sur la configuration de référence Batocera 45 en développement. Cette branche prépare la prochaine release ; la version stable n'est pas encore publiée. Le client Android reste en v0.2.0.

## Démonstration

[Voir la démo de 45 secondes sur YouTube](https://youtu.be/xEgMME6IQfo) · [MP4 original](../media/gamepad-demo.mp4)

La vidéo montre la configuration d'origine sous Batocera 44. Le paquet v0.4.0 cible Batocera 45 (x86_64, Wayland/LabWC) avec le lanceur Python `batocera-launch` et son hook Cemu. La compatibilité avec d'autres builds n'est pas garantie. Pour Batocera 44, utilisez la release précédente compatible.

## Fonctionnalités

- Écran GamePad virtuel en 854×480, placé automatiquement à côté des écrans physiques.
- Tactile Android limité au GamePad, audio TV et GamePad séparés.
- Démarrage et arrêt de Sunshine NoCursor avec les jeux Wii U.
- Activation automatique facultative du gyroscope des manettes physiques compatibles.
- Extra facultatif pour les Wiimotes via une Mayflash DolphinBar en mode 4.
- Installateur/updater permanent dans Applications (F1), interface bilingue FR/EN.

## Installation

1. Téléchargez le ZIP complet depuis les [releases GitHub](https://github.com/Therand90/batocera-wiiu-gamepad/releases), et non l'archive source automatique de GitHub. Pour la v0.4.0, utilisez la release correspondante lorsqu'elle sera publiée.
2. Décompressez-le dans un dossier accessible en écriture sur Batocera. Si possible, vérifiez le SHA-256 du ZIP à l'aide du fichier de contrôle fourni.
3. Fermez Cemu et Dolphin. Appuyez sur **F1**, ouvrez le dossier extrait et exécutez **Install WiiU GamePad.sh**. Aucun accès SSH n'est nécessaire. En alternative, lancez `bash install.sh` en root depuis ce dossier.
4. Choisissez les fonctionnalités facultatives avec `y/n`. Entrée conserve le choix proposé ; `o` est également accepté.
5. Redémarrez EmulationStation ou Batocera.
6. Installez l'APK **Moonlight WiiU spécifique au projet**, présent dans le dossier `android/` de la release, sur votre téléphone ou tablette.

Le paquet complet contient Sunshine NoCursor et l'APK Moonlight WiiU signé pour la production. Après installation et sauvegarde ou installation de l'APK, vous pouvez supprimer le dossier extrait. Si le client Android v0.2.0 de production est déjà installé, aucune mise à jour Android n'est nécessaire.

### Options facultatives

| Option | Fonctionnement |
| --- | --- |
| Gyroscope automatique | Active les capteurs de mouvement de la manette physique SDL affectée au GamePad émulé, si l'accéléromètre et le gyroscope sont disponibles. Activé par défaut à la première installation. |
| Extra Wiimote / DolphinBar | Détecte les Wiimotes allumées et leurs accessoires avant le lancement de Cemu, attribue les places libres après le GamePad, règle la sensibilité IR au niveau 5 et active les vibrations dans les profils générés. Désactivé par défaut à la première installation. |

Les deux options sont indépendantes et modifiables ultérieurement. Si elles sont toutes deux désactivées, la surcharge du lanceur Cemu est retirée. Le gyroscope Android et une simulation de mouvement pour les manettes sans gyro ne sont pas inclus. Les autres modèles nécessitent que SDL expose les deux capteurs ; la DualSense est le modèle validé sur la configuration de référence.

Pour l'extra Wiimote, sélectionnez le **mode 4 de la DolphinBar**, appairez et allumez les Wiimotes, puis branchez uniquement les accessoires requis par le jeu avant son lancement. Le Nunchuk et le MotionPlus sont détectés, mais **l'émulation native du MotionPlus reste limitée dans Cemu** ([#1717](https://github.com/cemu-project/Cemu/issues/1717)) ; Metroid Blast présente aussi un problème de visée connu ([#1716](https://github.com/cemu-project/Cemu/issues/1716)). La stabilisation IR avancée n'est pas chargée dans cette version. Le branchement à chaud des accessoires ou des Wiimotes pendant une partie n'est pas pris en charge par notre workflow. Seule la configuration DolphinBar a été testée ; les configurations mixtes avec des Wiimotes HID/Bluetooth natives ne sont pas garanties.

## Première connexion

1. Connectez les deux appareils au même réseau local.
2. Lancez un jeu Wii U depuis EmulationStation et attendez le démarrage de Cemu et Sunshine.
3. Ouvrez Moonlight WiiU et sélectionnez Batocera. Si la découverte échoue, appuyez sur **+** et saisissez uniquement son adresse IPv4 locale.
4. Moonlight affiche un code PIN à quatre chiffres. Ouvrez l'interface Web de Sunshine à `https://<IP-BATOCERA>:47990` depuis le réseau local.
5. Créez vos identifiants Web lors du premier accès (aucun compte par défaut), ou utilisez les identifiants existants après une mise à niveau. Saisissez le PIN dans **PIN Pairing**, puis connectez Moonlight.

Voir [l'appairage](pairing.md) et [les réglages Android](android.md). Conservez le profil 854×480 / 60 FPS ; le débit et le plein écran peuvent être ajustés. La petite bordure anti-gestes est intentionnelle.

## Mises à jour, options et désinstallation

Ouvrez **Applications (F1) → WiiU GamePad** :

- **Rechercher une mise à jour** : recherche une release stable GitHub plus récente, télécharge le ZIP et son fichier de contrôle, vérifie le SHA-256, conserve les options et nettoie les téléchargements temporaires. Les préreleases ne sont pas proposées.
- **Modifier les options** : modifiez chaque fonctionnalité sans nouvelle mise à jour, puis redémarrez EmulationStation.
- **Désinstaller** : retire la surcharge du lanceur, le hook, le service, les règles LabWC et le raccourci appartenant au projet, puis déplace le runtime dans une sauvegarde. Fermez les émulateurs avant l'opération et redémarrez Batocera ensuite. Les préférences Cemu/Batocera et données Android ne sont pas réinitialisées. Aucun jeu ni sauvegarde de jeu n'est supprimé. Un nouvel appairage Sunshine peut être nécessaire après réinstallation.

Le runtime est installé dans `/userdata/system/wiiu-gamepad` et le hook Wii U dans `/userdata/system/scripts`. Les mises à niveau conservent les fichiers d'appairage, certificats et identifiants Sunshine existants. Ne partagez pas ces fichiers privés. L'updater est aussi accessible en SSH via `/usr/bin/python /userdata/system/wiiu-gamepad/updater.py`.

## Notes et assistance

L'installateur active le tactile Wii U et fournit le réglage GamePad lorsqu'il est absent. Le service au démarrage et le hook restaurent une clé `wiiu.cemu_gamepad=true` manquante ; les valeurs explicites et réglages par jeu sont conservés. Les options facultatives utilisent le lanceur Batocera 45 et la configuration utilisateur, sans modifier `/usr`. Si une future version de Batocera modifie son lanceur, la compatibilité devra être vérifiée.

La PR Cemu [#2099](https://github.com/cemu-project/Cemu/pull/2099) corrige le problème de mixage audio DRC identifié dans ZombiU. Utilisez une version de Cemu qui intègre ce correctif.

[Architecture](architecture.md) · [Dépannage](troubleshooting.md) · [Configurations testées](tested.md) · [Provenance des builds](provenance.md)

## Licence et vie privée

Le code d'intégration est sous GPL-3.0. Sunshine, Moonlight et SDL conservent leurs licences et mentions de copyright. Aucun identifiant Sunshine, clé de signature privée, état d'appairage, bibliothèque système Wii U ou fichier de jeu propriétaire n'est distribué.
