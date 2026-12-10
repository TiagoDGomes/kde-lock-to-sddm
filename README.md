# KDE Lock to SDDM

Automatically redirects the KDE Plasma lock screen to the SDDM authentication interface.

Monitors KScreenLocker lock events through D-Bus and, when a session lock is detected, requests SDDM to display its Greeter. The original session remains active and locked in the background, preserving the user's running applications and processes.

This project was born out of frustration with the lack of native support for this functionality in KDE Plasma. Following the rejection of the feature request [KDE Bug 521219](https://bugs.kde.org/show_bug.cgi?id=521219), it provides an independent workaround for users who want this behavior.

Designed for KDE Plasma environments using SDDM and X11.
