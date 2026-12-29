# Font check

The Fonts setting can look right in AdsPower while a website sees something else. `Default` adds the
fonts of the system the profile claims, but does not hide the fonts of the computer that opens it
(tested 2026-12-29: a Windows profile opened on a Mac showed 8 of 8 Windows fonts and 8 of 8 Mac fonts;
with a custom list, 0 Mac fonts). No normal Windows PC has that mix.

## Which setting

| Profile says | Opened on | Fonts |
|---|---|---|
| Windows | Windows | `Default` |
| Mac | Mac | `Default` |
| Windows | Mac | `Custom`, with the Windows list below and nothing else. Or make it a Mac profile, if nobody has signed in yet |
| Mac | Windows | not tested: open it on a Mac, or make it a Windows profile if nobody has signed in yet |
| either | both, by different people | the `Custom` list for Windows; a Mac profile stays on Macs |

## Windows font list

Arial, Arial Black, Bahnschrift, Calibri, Cambria, Cambria Math, Candara, Comic Sans MS, Consolas,
Constantia, Corbel, Courier New, Ebrima, Gabriola, Gadugi, Georgia, Impact, Javanese Text, Lucida
Console, Lucida Sans Unicode, Malgun Gothic, Microsoft Himalaya, Microsoft JhengHei, Microsoft New
Tai Lue, Microsoft PhagsPa, Microsoft Sans Serif, Microsoft Tai Le, Microsoft YaHei, Microsoft Yi
Baiti, MingLiU-ExtB, Mongolian Baiti, MS Gothic, MV Boli, Myanmar Text, Palatino Linotype, Segoe
Print, Segoe Script, Segoe UI, Segoe UI Emoji, Segoe UI Symbol, SimSun, Sylfaen, Symbol, Tahoma,
Times New Roman, Trebuchet MS, Verdana, Webdings, Wingdings, Yu Gothic

(All of these showed up in the test. AdsPower on a Mac could not supply some others a real Windows 11 has,
for example Segoe UI Light and Nirmala UI, so they are left out.)

## Live check, before the first sign-in

1. Open the profile on the computer that will really use it, on a blank tab.
2. Open the console (Windows: `Ctrl + Shift + J`, Mac: `Cmd + Option + J`), paste this, press Enter:

```js
(() => {
  const x = document.createElement('canvas').getContext('2d');
  const w = f => { x.font = '72px ' + f; return x.measureText('mmmmmmmmmmlliWQ@#').width; };
  const has = f => ['monospace', 'serif', 'sans-serif'].some(b => Math.abs(w(`"${f}",${b}`) - w(b)) > 0.5);
  return JSON.stringify({
    says: navigator.platform,
    windows: ['Segoe UI', 'Calibri', 'Cambria', 'Consolas', 'Candara', 'Bahnschrift'].filter(has),
    mac: ['Helvetica Neue', 'Menlo', 'Monaco', 'Geneva', 'Lucida Grande', 'Avenir', 'PingFang SC'].filter(has),
    control: ['Zzqx Nofont'].filter(has)
  });
})()
```

3. Read it: `Win32` needs an empty `mac` list, `MacIntel` needs an empty `windows` list. `control` must
   always be empty, or the check itself did not work. One or two fonts of the other system can come from
   an installed program (Microsoft Office puts Calibri and Cambria on a Mac): most of the list is the
   real problem.
