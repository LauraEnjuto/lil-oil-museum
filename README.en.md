<p align="center">
  <img src="docs/img/en/banner.svg" alt="Lil Oil Museum" width="720" />
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/Espa%C3%B1ol-2f4a41?style=for-the-badge" alt="Español" /></a>
  <a href="README.en.md"><img src="https://img.shields.io/badge/English-b07b4a?style=for-the-badge" alt="English" /></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/paintings-10-c98a3a?style=flat-square&labelColor=1f2f2a" alt="10 oil paintings" />
  <img src="https://img.shields.io/badge/three.js-0.188-48708c?style=flat-square&labelColor=1f2f2a&logo=threedotjs&logoColor=white" alt="three.js 0.188" />
  <img src="https://img.shields.io/badge/Vite-7-8a6674?style=flat-square&labelColor=1f2f2a&logo=vite&logoColor=white" alt="Vite 7" />
  <img src="https://img.shields.io/badge/Node-20.19%2B-5f8a5a?style=flat-square&labelColor=1f2f2a&logo=nodedotjs&logoColor=white" alt="Node 20.19+" />
</p>

A small 3D museum of the oil paintings I have made over the years. Walk around the room, click a painting and **step inside it**: the paint splits into layers and carries on beyond the canvas.

<p align="center">
  <img src="docs/img/hero.webp" alt="Walking along the wall, stepping into the Ochre robin and coming back" width="900" />
</p>

## ✨ What's inside

- 🖼️ **Ten oil paintings**, each with its own world inside
- 🚪 **In and out in a single movement**, and you can turn back halfway
- 🖌️ **Everything around the canvas comes from the painting itself**, its brushstrokes and its colours
- 🌸 **Petals and leaves** drifting by, in worlds that shift as you look around
- 🎨 **The room changes colour** with the painting in front of you
- 🔊 **Ambient sound** generated in the browser, off until you turn it on
- 📱 Works with mouse, keyboard and touch, and respects the reduced motion setting

The museum itself is in Spanish.

## 🎨 Inside the paintings

<table>
  <tr>
    <td width="50%"><img src="docs/img/autumn.webp" alt="Stepping into Autumn by the stream" width="100%" /></td>
    <td width="50%"><img src="docs/img/robin-blue.webp" alt="Stepping into Blue robin" width="100%" /></td>
  </tr>
  <tr>
    <td align="center"><b>Autumn by the stream</b> · 2011</td>
    <td align="center"><b>Blue robin</b> · 2026 ¹</td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/img/ballerinas.webp" alt="Stepping into Ballerinas" width="100%" /></td>
    <td width="50%"><img src="docs/img/the-kiss.webp" alt="Stepping into The kiss" width="100%" /></td>
  </tr>
  <tr>
    <td align="center"><b>Ballerinas</b> · 2016 ³</td>
    <td align="center"><b>The kiss</b> · 2014 ²</td>
  </tr>
</table>

<details>
<summary><b>See the other six paintings</b></summary>

<br />

<table>
  <tr>
    <td width="50%"><img src="docs/img/robin-pink.webp" alt="Stepping into Pink robin" width="100%" /></td>
    <td width="50%"><img src="docs/img/robin-ochre.webp" alt="Stepping into Ochre robin" width="100%" /></td>
  </tr>
  <tr>
    <td align="center"><b>Pink robin</b> · 2026 ¹</td>
    <td align="center"><b>Ochre robin</b> · 2026 ¹</td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/img/white-roses.webp" alt="Stepping into White roses" width="100%" /></td>
    <td width="50%"><img src="docs/img/pink-roses.webp" alt="Stepping into Roses" width="100%" /></td>
  </tr>
  <tr>
    <td align="center"><b>White roses</b> · 2010 ⁵</td>
    <td align="center"><b>Roses</b> · 2010 ⁵</td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/img/fruit.webp" alt="Stepping into Pears and apples" width="100%" /></td>
    <td width="50%"><img src="docs/img/siesta.webp" alt="Stepping into Nap among flowers" width="100%" /></td>
  </tr>
  <tr>
    <td align="center"><b>Pears and apples</b> · 2011</td>
    <td align="center"><b>Nap among flowers</b> · 2025 ⁴</td>
  </tr>
</table>

</details>

<sub>Original work by: ¹ [Nataly Derevyanko](https://www.etsy.com/shop/ArtFable) · ² Gustav Klimt · ³ Konstantin Razumov, ["Is Mum out there?"](https://www.invaluable.com/auction-lot/russian-art-razumov-konstantin-born-1974-is-mum-o-2007-c-enlhcdyo4s) · ⁴ Konstantin Razumov · ⁵ Lola Ades</sub>

## 🚶 A walk around the room

The wall is a ring: after the last painting comes the first one again.

<p align="center">
  <img src="docs/img/walk.webp" alt="Walking along the museum wall, with a label beside each painting" width="900" />
</p>

| To… | Mouse or touch | Keyboard |
|---|---|---|
| Walk around the room | Drag or use the wheel | <kbd>←</kbd> <kbd>→</kbd> |
| Go to the first or the last | "Todos los cuadros" | <kbd>Home</kbd> <kbd>End</kbd> |
| Step into a painting | Click it | <kbd>Enter</kbd> |
| Look around | Move the mouse or slide your finger | |
| Move closer or away inside | Wheel | |
| Go back to the room | "Volver a la sala" | <kbd>Esc</kbd> |

## 🚀 Getting started

You need **Node 20.19 or later** (on version 22, from 22.12).

**1.** Install the dependencies:

```powershell
npm install
```

**2.** Open the museum at http://localhost:5190:

```powershell
npm run dev
```

To publish it, `npm run build` leaves the site ready in `dist/`. It is all static files, so any host will do.

> [!TIP]
> Add `?cuadros=20` to the address to try a longer wall, or `#debug` to open the settings panel.

## 🧠 How it works

```mermaid
flowchart LR
    photo["Photo of the painting"] --> flat["Straight canvas in neutral light"]
    flat --> layers["Cut-out layers"]
    flat --> strokes["Surroundings made from the paint itself"]
    layers --> world["3D world"]
    strokes --> world
    world --> museum["The museum"]
```

The Python scripts in `tools/` straighten the photo, even out the light and split the painting into layers. Then three.js places each layer at its own depth and the camera travels through the frame.

| Folder | Contents |
|---|---|
| `src/Experience/` | The museum: camera, walk, labels, sound and worlds |
| `src/shaders/` | The relief of the paint, the wall and the petals |
| `static/` | The paintings and the layers of each world |
| `paintings/` | The original photos and the corrected canvases |
| `tools/` | The scripts that prepare the paintings and their worlds |

The details of each painting are in [paintings.js](src/Experience/paintings.js), and what is inside them, in [worlds.js](src/Experience/worlds.js).

## 🖼️ About the paintings

I painted all of these oils by hand. Several are copies of works by other artists:

- **The three robins.** Original work by: [Nataly Derevyanko](https://www.etsy.com/shop/ArtFable)
- **The kiss.** Original work by: Gustav Klimt
- **Ballerinas.** Original work by: Konstantin Razumov, "Is Mum out there?"
- **Nap among flowers.** Original work by: Konstantin Razumov
- **White roses** and **Roses.** Original work by: Lola Ades
