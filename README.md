# Epson Projector Plugin for Harmony-NG

Control your **network-connected Epson projectors** from a Harmony-NG Hub. Power, input switching, AV mute, colour mode and Wake-on-LAN, with live power, input, mute and colour-mode state reported back to the Hub - all over the local network. Supports **PJLink** (TCP 4352), Epson's native **ESC/VP.net** (TCP 3629) and **Epson Web Control** (HTTP), chosen automatically or by setting. No IR emitter required.

![Epson](https://img.shields.io/badge/Epson-Projector-blue)
[![GitHub Release](https://img.shields.io/github/v/release/mase1981/hng-intg-epson?style=flat-square)](https://github.com/mase1981/hng-intg-epson/releases)
![License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)
[![GitHub issues](https://img.shields.io/github/issues/mase1981/hng-intg-epson?style=flat-square)](https://github.com/mase1981/hng-intg-epson/issues)
![GitHub Downloads (all assets, all releases)](https://img.shields.io/github/downloads/mase1981/hng-intg-epson/total?style=flat-square)
[![Buy Me A Coffee](https://img.shields.io/badge/buy%20me%20a%20coffee-donate-yellow.svg?style=flat-square)](https://buymeacoffee.com/meirmiyara)
[![PayPal](https://img.shields.io/badge/PayPal-donate-blue.svg?style=flat-square)](https://paypal.me/mmiyara)
[![Github Sponsors](https://img.shields.io/badge/GitHub%20Sponsors-30363D?&logo=GitHub-Sponsors&logoColor=EA4AAA&style=flat-square)](https://github.com/sponsors/mase1981)

The same projector control as the [Unfolded Circle integration](https://github.com/mase1981/uc-intg-epson), as a native Harmony-NG plugin.

## Supported Devices

Network-connected Epson projectors: the **Home Cinema / EH-TW** series, the **LS / QB laser** models (for example LS12000 and QB1000) and **EB / PowerLite** business projectors. The plugin speaks three protocols and uses the one the projector answers:

- **PJLink** (TCP 4352) - common on business and large-venue models and many home models.
- **ESC/VP.net** (TCP 3629) - Epson's native protocol, used by home cinema models that do not offer PJLink.
- **Web Control** (HTTP) - the projector's web interface; also usable for control, and the way to change the colour mode on a projector that is controlled over PJLink.

The projector must have **network control enabled** and be reachable from the Hub.

The plugin links the Hub's BearSSL only for MD5 (PJLink authentication and Web Control Digest); it uses no TLS.

## Features

- **Power** - discrete on and off, and toggle, with warm-up and cool-down handled.
- **Inputs** - HDMI 1 to 4, Computer 1 and 2, Video, S-Video, Component, USB, LAN, Screen Mirroring and HDBaseT, as the projector offers them.
- **AV mute** - mute, unmute and toggle (blanks picture and sound).
- **Colour mode** - a select with 16 picture presets (Auto, Natural, Cinema, Theatre, Theatre Black 1 and 2, Bright Cinema, Dynamic, Vivid, Game, Photo, Presentation, THX, Digital Cinema, Stage, B&W Cinema). Models without a preset refuse it with a short reason.
- **Live state** - power, input, mute and colour mode are read from the projector and reported to the Hub, also when changed with the projector's own remote.
- **Wake-on-LAN** - optional magic packet so a projector in deep standby can be switched on.
- **Auto-detect** - tries PJLink, then ESC/VP.net, then Web Control, and keeps the one that answers.
- **Model aware** - the product name is read once; business models do not offer the home cinema presets.
- **Raw commands** - `Raw:<command>` sends one PJLink (`%1POWR ?`) or ESC/VP21 (`LAMP?`) command for anything not listed here.
- **Up to 4 projectors** per Hub.

### Not supported

- Lamp or light-source hours, serial number, firmware and error status (Harmony-NG has no sensor state).
- Six of the 22 colour modes (3D Cinema, 3D Dynamic, 3D THX, x.v. Color, Adobe RGB, AutoColor): a select holds at most 16 options.
- Projectors without a network port.

---
## Support Development

If you find this plugin useful, consider supporting development:

[![GitHub Sponsors](https://img.shields.io/badge/Sponsor-GitHub-pink?style=for-the-badge&logo=github)](https://github.com/sponsors/mase1981)
[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?style=for-the-badge&logo=buy-me-a-coffee&logoColor=black)](https://www.buymeacoffee.com/meirmiyara)
[![PayPal](https://img.shields.io/badge/PayPal-00457C?style=for-the-badge&logo=paypal&logoColor=white)](https://paypal.me/mmiyara)

Your support helps maintain this plugin. Thank you!
---

## How It Works

Control is **fully local** over the projector's network connection. The Hub's device list gives the plugin each projector's address, settings and input list; the plugin polls the projector (every 10 seconds, every 2 seconds for half a minute after a command) and reports its state to the Hub.

- With **PJLink** every command opens its own short connection, as the specification asks; with **ESC/VP.net** one connection stays open; **Web Control** uses one HTTP request per query or command.
- Colour mode over PJLink is read and set through Web Control, which the plugin tries with the password you entered, or with none. If the projector refuses, it leaves Web Control alone for 5 minutes (or until the password changes) and the colour mode answers "colour mode needs the Web Control password". Over ESC/VP.net and Web Control it needs nothing more.
- While the projector warms up it is reported as **on**; while it cools down it is reported as **off**. A projector that cannot be read for three polls in a row is reported as **unknown**.
- A **PowerOn that arrives during cool-down** is acknowledged at once and sent when cooling ends (waiting at most 2 minutes). If the projector never gets there the request is dropped and the reported state shows it.
- The input is only reported while the projector is on, and only when it matches an input of the device's input list.
- A command the projector refuses is answered with a short reason (for example "not possible in this state"). A command that was sent but not answered gets no answer, since it may have worked; the next state report shows what happened.

## Requirements

- Harmony-NG 4.1.0 or later.
- For the **Colour mode** select on the device page, a Hub release that has select controls for plugin commands. On Harmony-NG 4.1.3 and earlier `ColorMode` shows as a plain button; it still works through the API with an `option` (one of the presets).
- An Epson projector with **network control enabled** (PJLink, or the network/ESC/VP.net setting of your model), on the same network as the Hub.
- A **static IP** or DHCP reservation for the projector (strongly recommended).
- Optional: the **PJLink password** and the **Web Control / monitor password**, if set on the projector.

## Installation

1. Download the latest `epson-projector-v<version>-plugin-v4-time64.tar.gz` from the [**Releases**](https://github.com/mase1981/hng-intg-epson/releases) page, (the SHA-256 is in the `epson.hash` file of the same release).
2. In the Hub's web app go to **Settings -> Plugins**, choose **Install another way** and **Upload an archive**, and select the `.tar.gz`. Enter the SHA-256 from the `epson.hash` file in the checksum field: an upload without one is treated as a development install, one with the checksum is verified.
3. Add a device with the plugin **Epson Projector** (device type `projector`).

Installing from a community repository (**Settings -> Plugins -> Repositories**) is coming soon.

## Configuration

| Field | Meaning |
|-------|---------|
| **IP Address or Host Name** | The projector's address or host name. |
| **Port** | `0` uses the default of the protocol (PJLink 4352, ESC/VP.net 3629, Web Control 80). In auto mode the port applies to PJLink. |
| **Protocol** | `auto` (recommended), `pjlink`, `escvpnet` or `webcontrol`. An unknown value is treated as `auto`. |
| **PJLink password** | Only if set on the projector. |
| **Web Control password** | Only if set on the projector (the ESC/VP.net monitor password is the same one). Leave it empty if none is set; the colour mode on a projector controlled over PJLink then still works through Web Control. |
| **MAC address** | Optional. Enables Wake-on-LAN. |

The **Check** button next to the address asks the projector for its model and reports which protocol answered; it only reads, nothing is changed on the projector.

To see the projector's state in the Hub, open the device's settings and set **State source** to **Plugin**. Add the input commands you need (HDMI 1, HDMI 2, ...) to the device's input list; the plugin matches the projector's input to those commands.

## Commands

| Command | Notes |
|---------|-------|
| `PowerOn`, `PowerOff`, `PowerToggle` | Wake-on-LAN is sent first when the projector is not on and a MAC address is known. |
| `InputHdmi1` ... `InputHdmi4`, `InputHdmi`, `InputComputer1`, `InputComputer2`, `InputComputer`, `InputVideo`, `InputSVideo`, `InputComponent`, `InputUsb`, `InputLan`, `InputScreenMirroring`, `InputHdbaset`, `InputSdi`, `InputWirelessHd` | Only the inputs the projector has work; the others answer with a reason. `InputSdi` and `InputWirelessHd` need ESC/VP.net or Web Control. An input sent while the projector warms up, or while a `PowerOn` waits for the cool-down, is held and set once the projector is on. |
| `AvMuteOn`, `AvMuteOff`, `AvMuteToggle` | |
| `ColorMode` | Select; the option is one of the 16 presets above (a plain button with an `option` on Harmony-NG 4.1.3 and earlier). Business models refuse the home cinema presets. |
| `Raw:<command>` | One PJLink command (`%1` or `%2`, four capitals, a space, a short argument) or one ESC/VP21 verb (`LAMP?`, `PWR ON`). Anything else is refused. |

## Wake-on-LAN

Wake-on-LAN only works when the projector keeps its network alive in standby. Set the projector's **Standby / Network** option to *Communication On* (the wording varies by model). A projector that closes its network in standby cannot be switched on over the network at all; it needs the MAC address here and a model that listens for the magic packet. The QB1000 does not wake from a magic packet; it is switched on by `PowerOn` over the network with *Communication On*. Without a configured MAC address the plugin uses the one it learned from the Hub's ARP table while the projector was reachable.

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| No state, or the state shows unknown | The projector does not answer on any protocol. Check that network control is enabled, the address is right, and that a VLAN or firewall does not block 4352, 3629 or 80. Many models close the network in standby: set Standby / Network to *Communication On*. |
| "password rejected" | The projector has a password. Enter the PJLink password, or the Web Control / monitor password for ESC/VP.net and Web Control. |
| Colour mode answers "colour mode needs the Web Control password" | The projector is controlled over PJLink and its Web Control refused the empty password; enter the Web Control password. The plugin tries again after 5 minutes, or at once when the password is changed. |
| Input is not shown in the Hub | The input must be in the device's input list, with its command (for example `InputHdmi1`). |
| An input command answers "not possible in this state" | Most projectors only accept an input while on. |
| Works with Home Assistant but not here | Set the protocol to `escvpnet` or leave it on `auto`, and enter the monitor / Web Control password if one is set. Projectors with no network port can only be controlled by infrared. |

## Disclaimer

This is an independent community project. It is not affiliated with, endorsed by, sponsored by or in partnership with Seiko Epson Corporation. Epson and its product names are trademarks of their respective owners and are used only to identify compatible devices. The plugin uses only public protocols and published documentation (the PJLink specification of the JBMIA, Epson's ESC/VP21 and ESC/VP.net command documentation, and the projector's own Web Control interface) and contains no vendor code.

## Credits

- **Developer**: Meir Miyara
- **Protocols**: PJLink, Epson ESC/VP.net and Epson Web Control.
- **Harmony-NG**: the Hub and plugin framework ([Harmony-NG](https://github.com/Harmony-NG)).

## License

MIT License - see the LICENSE file.

## Support & Community

- **GitHub Issues**: [Report bugs and request features](https://github.com/mase1981/hng-intg-epson/issues)
- **Developer**: [Meir Miyara](https://www.linkedin.com/in/meirmiyara)

---

**Made with care for the Harmony-NG community**

**Thank You**: Meir Miyara
