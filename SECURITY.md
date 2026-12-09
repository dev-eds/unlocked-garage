# Security

## Reporting a problem

Please don't open a public issue for a security problem. Use the repository's **Security > Report a vulnerability**
form (or the private contact on the page you downloaded Unlocked Garage from).

Say what you found, which version, and how to reproduce it. You'll get an answer, and a fix goes into the next release
with credit if you want it.

## What counts

Unlocked Garage runs on your own computer, and the PS5 talks to it over your home network. A security problem is, for
example:

- a way for another device on the network to reach the app's pages, its files or the saves it holds;
- the app sending a save, an account ID or an account credential anywhere it shouldn't;
- a crafted save or zip that makes the app write outside its own folders;
- a downloaded key file, 3D asset or installer that is not the one the app expects.

## Versions

Only the latest release gets security fixes. This fork does **not** use the original project's self-updater: it never
downloads or installs an update by itself. Update it by running a newer installer, replacing the portable folder, or
rebuilding from source.

## Downloads

Download Unlocked Garage only from the source you trust. The original Save Garage releases are at
[github.com/NotHGM/save-garage/releases](https://github.com/NotHGM/save-garage/releases); they are not this fork.
Fake "GTA 6" tools spread malware. If you are not sure where an installer came from, do not run it.
