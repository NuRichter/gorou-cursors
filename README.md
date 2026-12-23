<img src="media/title.webp" width="100%" alt="Five small Gorous standing on the word GOROU. One salutes, one eats dango, one tilts his head, one hugs a ball, and one holds an umbrella over his tail.">

An animated mouse pointer set starring Gorou, the general of the Watatsumi army, and his very honest tail. There are sixteen of him, one for every job your pointer does. He eats sweets while things load, signs your notes with his own paw, and insists there will be no ear rubbing. His tail disagrees.

**Get it for [Windows](#windows), [Linux](#linux) or [macOS](#macos).** It is free, and removing it brings your old pointer back.

<img src="media/story.webp" width="100%" alt="The pointer types a message to the Watatsumi Army that says Drills at dawn, don't be late, and sends it. He dozes off while it loads. The army answers Yes, General, ear rub for luck? He says no, and his tail wags so hard that paw prints and hearts sweep the window away.">

## Meet the sixteen

<table>
<tr>
<td align="center" valign="top" width="25%"><img src="media/poses/normal.webp" width="180" alt="Saluting with a big fanged grin, next to an arrow"><br><b>Normal</b><br>General Gorou, reporting for duty.</td>
<td align="center" valign="top" width="25%"><img src="media/poses/help.webp" width="180" alt="Tilting his head with one ear up and one ear down, next to a question mark"><br><b>Help</b><br>The puppy head tilt. It works on everyone.</td>
<td align="center" valign="top" width="25%"><img src="media/poses/working.webp" width="180" alt="Eating three colour dango with his eyes shut in bliss, next to a loading ring"><br><b>Working</b><br>Sweets! He hardly ever gets them.</td>
<td align="center" valign="top" width="25%"><img src="media/poses/busy.webp" width="180" alt="Asleep while hugging his own fluffy tail, next to an hourglass"><br><b>Busy</b><br>Says he is on guard. He is not on guard.</td>
</tr>
<tr>
<td align="center" valign="top"><img src="media/poses/precision.webp" width="180" alt="Drawing his bow with one eye shut and the arrow hitting the crosshair"><br><b>Precision</b><br>Ears forward, breath held. Bullseye.</td>
<td align="center" valign="top"><img src="media/poses/text.webp" width="180" alt="Reading a battle plan scroll and nodding, next to a text cursor"><br><b>Text</b><br>Studies the plan and nods like he wrote it.</td>
<td align="center" valign="top"><img src="media/poses/handwriting.webp" width="180" alt="Writing with his tongue out, then stamping a gold paw print, next to a pen"><br><b>Handwriting</b><br>Signs every order with his own paw.</td>
<td align="center" valign="top"><img src="media/poses/unavailable.webp" width="180" alt="Arms crossed in an X with his ears pinned back while his tail wags, next to a no entry sign"><br><b>Unavailable</b><br>No ear rubbing. His tail did not get the message.</td>
</tr>
<tr>
<td align="center" valign="top"><img src="media/poses/vertical.webp" width="180" alt="Hopping up and down with his paws up, next to an up and down arrow"><br><b>Vertical resize</b><br>Boing. Boing.</td>
<td align="center" valign="top"><img src="media/poses/horizontal.webp" width="180" alt="Sniffing to the left and then to the right, next to a left and right arrow"><br><b>Horizontal resize</b><br>Something smells good. Over there. No, over there.</td>
<td align="center" valign="top"><img src="media/poses/diagonal1.webp" width="180" alt="Digging in the sand and holding up a pink pearl, next to a diagonal arrow"><br><b>Diagonal resize</b><br>Digs until he finds treasure. A sango pearl!</td>
<td align="center" valign="top"><img src="media/poses/diagonal2.webp" width="180" alt="A big stretch with one arm up and a huge yawn, next to the other diagonal arrow"><br><b>Other diagonal</b><br>The morning stretch, then the full dog shake.</td>
</tr>
<tr>
<td align="center" valign="top"><img src="media/poses/move.webp" width="180" alt="Planting his war banner while Geo crystals circle him, next to four arrows"><br><b>Move</b><br>Inuzaka All-Round Defense. Nobody gets past.</td>
<td align="center" valign="top"><img src="media/poses/alternate.webp" width="180" alt="Catching a red ball and hugging it, next to an arrow"><br><b>Alternate</b><br>Catch! Again! Again!</td>
<td align="center" valign="top"><img src="media/poses/link.webp" width="180" alt="Melting under a head pat, then pouting with his arms crossed while his tail wags, next to an arrow"><br><b>Link</b><br>A soldier sneaks a head pat for luck. He melts.</td>
<td align="center" valign="top"><img src="media/poses/extra.webp" width="180" alt="Holding an umbrella over his tail in the rain, next to an arrow"><br><b>Extra</b><br>Lets his own head get wet. The tail stays dry.</td>
</tr>
</table>

## Windows

<img src="media/poses/link.webp" align="right" width="130" alt="">

For Windows 10 and 11. You do not need to be an administrator.

1. Download [Gorou-Windows.zip](https://github.com/NuRichter/gorou-cursors/releases/latest/download/Gorou-Windows.zip).
2. Right click the file and choose **Extract All**.
3. Open the new folder and double click **Install**.

A small black window opens and says **Done**. Your pointer has already changed, so there is nothing to restart.

If a blue box says "Windows protected your PC", click **More info**, then **Run anyway**. Windows shows it for files that few people have downloaded so far. Curious what it does? Everything is in `cursors\setup.ps1`, and you can open that in Notepad.

**Make him bigger or smaller.** Open Settings, then Accessibility, then Mouse pointer and touch, and move the Size slider. On Windows 10 it is under Ease of Access, then Mouse pointer.

**Go back to your old pointer.** Double click **Uninstall** in the same folder. If you deleted the folder, download it again and do the same.

<details>
<summary>I would rather paste one line</summary>

Open the Start menu, type `powershell`, press Enter, and paste this:

```powershell
irm https://raw.githubusercontent.com/NuRichter/gorou-cursors/main/install.ps1 | iex
```

To undo it later, press the Windows key and R together, paste this, and press Enter:

```text
%LOCALAPPDATA%\Cursors\Gorou-setup\Gorou-Windows\Uninstall.cmd
```

</details>

## Linux

<img src="media/poses/text.webp" align="right" width="110" alt="">

Works on GNOME, KDE Plasma, Cinnamon, MATE, Xfce, Hyprland and Sway. You do not need root.

1. Open a terminal.
2. Paste this line and press Enter.

   ```sh
   curl -fsSL https://raw.githubusercontent.com/NuRichter/gorou-cursors/main/install.sh | sh
   ```

3. When it says **Done**, log out and log back in, so every app picks up the new pointer.

**Make him bigger or smaller.** Run the same line with a size at the end. You can pick 32, 48, 64 or 96.

```sh
curl -fsSL https://raw.githubusercontent.com/NuRichter/gorou-cursors/main/install.sh | sh -s -- --size 64
```

**Go back to your old pointer.**

```sh
curl -fsSL https://raw.githubusercontent.com/NuRichter/gorou-cursors/main/install.sh | sh -s -- --remove
```

<details>
<summary>I would rather do it by hand</summary>

1. Download [Gorou-Linux.tar.xz](https://github.com/NuRichter/gorou-cursors/releases/latest/download/Gorou-Linux.tar.xz).
2. Unpack it into `~/.local/share/icons`. Create that folder if you do not have it.
3. Pick **Gorou** in your pointer settings. On GNOME that is the Tweaks app, under Appearance. On KDE Plasma it is System Settings, under Cursors.

FreeBSD and the other BSDs use the same kind of theme, so these steps should work there too. Nobody has tested it yet.

</details>

## macOS

<img src="media/poses/diagonal1.webp" align="right" width="130" alt="">

macOS has no setting for custom pointers. A free app called Mousecape adds one. These steps are for macOS 14 and newer.

1. Download [Mousecape](https://github.com/sdmj76/Mousecape-swiftUI/releases/latest), unzip it, and drag it into your Applications folder.
2. Open Mousecape. The first time, your Mac will block it, because its maker is not registered with Apple. Close the message, open System Settings, then Privacy & Security, scroll down, and click **Open Anyway**.
3. Download [Gorou-macOS.zip](https://github.com/NuRichter/gorou-cursors/releases/latest/download/Gorou-macOS.zip) and double click it to unzip.
4. Double click **Gorou.cape**. It opens in Mousecape.
5. Select **Gorou** in the list and click the checkmark at the top right. A small ring counts to 48. When it is gone, move your mouse and there he is.
6. In Mousecape, open Settings, then General, and turn on **Apply at Login**. Without this your old pointer returns after a restart.

**Make him bigger or smaller.** In Mousecape, open Settings, then General, and move the Cursor Scale slider.

**Go back to your old pointer.** In the menu bar, choose File, then Reset System Cursor.

<details>
<summary>My Mac is older than macOS 14</summary>

Use the [original Mousecape](https://github.com/alexzielenski/Mousecape/releases) and open **Gorou for older Macs.cape** instead. It is a little less smooth, because that version can only play 24 frames per pointer. Nobody has tested it on an old Mac yet.

</details>

## How big is he?

<img src="media/sizes.webp" width="760" alt="The normal pointer at 32, 48, 64 and 96 pixels, on white and on a dark background">

These are the real sizes. Below 80 pixels the arrow is drawn larger next to him, so you can still see where you are pointing. A thin white edge keeps him visible on dark windows.

Windows starts at 64 and Linux starts at 48. On a Mac he starts at the normal pointer size, which is small, so try the slider.

## If something looks wrong

<img src="media/poses/help.webp" align="right" width="130" alt="">

**Some apps still show the normal pointer.** Close those apps and open them again. A few games and drawing apps bring their own pointers, and no theme can change those.

**He is tiny.** Every system has a size setting. Look for "Make him bigger or smaller" in your section above.

**The pointer went back to normal on Windows.** Choosing another Windows theme also swaps the pointer. Open Settings, Personalization, Themes, Mouse cursor, and pick **Gorou** from the list.

**The pointer went back to normal on a Mac.** Turn on Apply at Login in Mousecape.

**Something else?** [Tell me about it](https://github.com/NuRichter/gorou-cursors/issues) and say which system you use.

## Build it yourself

<img src="media/poses/handwriting.webp" align="right" width="130" alt="">

You need Python 3.11 or newer.

```sh
git clone https://github.com/NuRichter/gorou-cursors
cd gorou-cursors
pip install -r requirements.txt
python src/build.py
```

After a few minutes the three packages are in `dist`.

He is not a picture that gets bent around. Every frame of him is drawn again from shapes, the way you would draw him by hand, so an ear can twitch and a tail can wag at any size.

| Where | What |
| --- | --- |
| `src/head.py` | His face, eyes, spiky hair, white lock, hair clip and dog ears. |
| `src/body.py` | His clothes, armor, gloves, rope belt, boots and his big fluffy tail. |
| `src/props.py` | The dango, the bow, the scroll, the umbrella, the banner, the pearl, the hearts, and a hand from the army. |
| `src/poses.py` | The acting. One short scene per pose, with hips, chest and head that move on their own, and a tail and ears that swing after every move. |
| `src/states.py` | Puts the pointer symbol on top and makes it move with him. |
| `src/story.py` | The little film at the top of this page. |
| `src/formats.py` | Writes pointer files for Windows, Linux and macOS. |
| `art` | The pointer symbols, drawn by hand. |
| `tests` | Installs the packages on real systems and checks the result. |

Two things worth knowing if you make your own set:

- **Windows** quietly refuses an animated pointer when any picture inside a frame starts after byte 65535. Nothing tells you why. That is why this set stops at 128 pixels.
- **macOS** plays at most 24 frames per pointer on its own. Mousecape gets around that on newer Macs with Apple silicon, and skips frames on the others. The speed stays the same.

Every pose runs at 20 frames per second and loops without a visible jump, for 1100 frames in total.

### What has been tested

GitHub installs the packages on Windows Server 2022 and 2025, Ubuntu 24.04, Debian 12, Fedora, Arch and macOS 15. It checks that the system really uses the new pointers. On Windows and Linux it also removes them and checks that the old settings are back. All sixteen pointers were also loaded on a normal Windows 11 computer.

Nobody has tried Windows 10, a running KDE, Hyprland or Sway desktop, a BSD, an Intel Mac, macOS 14 or macOS 26 yet. If you have one of those, [tell me how it went](https://github.com/NuRichter/gorou-cursors/issues).

## Credits

<img src="media/poses/extra.webp" align="right" width="150" alt="">

All works by [NuRichter](https://github.com/NuRichter).

Gorou is a character from Genshin Impact by HoYoverse. This is a fan project and has no connection to them.

The code is under the [MIT License](LICENSE). The artwork is free to use and share for anything that is not commercial, as long as you credit NuRichter. The details are in [art/LICENSE](art/LICENSE).

Want company for him on your desk? There is [kazuha-cursors](https://github.com/NuRichter/kazuha-cursors), [wanderer-cursors](https://github.com/NuRichter/wanderer-cursors) and [venti-cursors](https://github.com/NuRichter/venti-cursors).

If you like him, leave a star. His tail will wag. He will tell you it is not wagging.
