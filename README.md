# Jesvi Store

Standalone utilities for Jesvi iOS 16.5 with rootless Sileo. Add https://gabiultra70-cmd.github.io/jesvi-store/ under Sources.

Version 1.0.1 has explicit application directory entries and keeps the iOS 15 minimum in the executable and Info.plist. Jesvi's Sileo can fail to resolve the virtual firmware package during installation.

Search for Jesvi Web Check, Jesvi Focus or Jesvi Distance. Web Check contacts example.com only when you tap Check connection. Focus and Distance work offline. No background services. Installation on the S20 Ultra is pending hardware confirmation.

The main branch contains the Objective-C source and package generator. GitHub Actions compiles the apps with Xcode and publishes a flat APT repository to the packages branch. The apps are ad hoc signed. The APT index has SHA-256 checksums and no GPG signature.

