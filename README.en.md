<p align="center">
  <a href="https://lauraenjuto.github.io/lil-oil-museum/"><img src="docs/img/en/banner.svg" alt="Lil Oil Museum" width="720" /></a>
</p>

<p align="center">
  <a href="https://lauraenjuto.github.io/lil-oil-museum/"><img src="https://img.shields.io/badge/Visit_the_museum-%E2%86%92-c98a3a?style=for-the-badge&labelColor=b07b4a" alt="Visit the museum" /></a>
</p>

<p align="center">
  <a href="README.md">Español</a> · <b>English</b>
</p>

A small 3D museum of the oils I have painted by hand over the years. Walk around the room, click a painting and **step inside it**: the paint splits into layers and carries on beyond the canvas.

Visit it in your browser, on a computer or a phone: **[lauraenjuto.github.io/lil-oil-museum](https://lauraenjuto.github.io/lil-oil-museum/)**. The museum itself is in Spanish.

<p align="center">
  <a href="https://lauraenjuto.github.io/lil-oil-museum/"><img src="docs/img/hero.webp" alt="Walking along the wall, stepping into the Ochre robin and coming back" width="900" /></a>
</p>

## 🎨 The paintings

There are ten, each with its own world inside. Everything around the canvas comes from the painting itself, its brushstrokes and its colours.

<table>
  <tr>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/autumn.webp" alt="Stepping into Autumn by the stream" width="100%" />
      <br /><b>Autumn by the stream</b> · 2011
    </td>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/robin-blue.webp" alt="Stepping into Blue robin" width="100%" />
      <br /><b>Blue robin</b> · 2026<br /><sub>Original work by: <a href="https://www.etsy.com/shop/ArtFable">Nataly Derevyanko</a></sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/ballerinas.webp" alt="Stepping into Ballerinas" width="100%" />
      <br /><b>Ballerinas</b> · 2016<br /><sub>Original work by: Konstantin Razumov, <a href="https://www.invaluable.com/auction-lot/russian-art-razumov-konstantin-born-1974-is-mum-o-2007-c-enlhcdyo4s">"Is Mum out there?"</a></sub>
    </td>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/the-kiss.webp" alt="Stepping into The kiss" width="100%" />
      <br /><b>The kiss</b> · 2014<br /><sub>Original work by: Gustav Klimt</sub>
    </td>
  </tr>
</table>

<details>
<summary><b>See the other six paintings</b></summary>

<br />

<table>
  <tr>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/robin-pink.webp" alt="Stepping into Pink robin" width="100%" />
      <br /><b>Pink robin</b> · 2026<br /><sub>Original work by: <a href="https://www.etsy.com/shop/ArtFable">Nataly Derevyanko</a></sub>
    </td>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/robin-ochre.webp" alt="Stepping into Ochre robin" width="100%" />
      <br /><b>Ochre robin</b> · 2026<br /><sub>Original work by: <a href="https://www.etsy.com/shop/ArtFable">Nataly Derevyanko</a></sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/white-roses.webp" alt="Stepping into White roses" width="100%" />
      <br /><b>White roses</b> · 2010<br /><sub>Original work by: Lola Ades</sub>
    </td>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/pink-roses.webp" alt="Stepping into Roses" width="100%" />
      <br /><b>Roses</b> · 2010<br /><sub>Original work by: Lola Ades</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/fruit.webp" alt="Stepping into Pears and apples" width="100%" />
      <br /><b>Pears and apples</b> · 2011
    </td>
    <td width="50%" align="center" valign="top">
      <img src="docs/img/siesta.webp" alt="Stepping into Nap among flowers" width="100%" />
      <br /><b>Nap among flowers</b> · 2025<br /><sub>Original work by: Konstantin Razumov</sub>
    </td>
  </tr>
</table>

</details>

## 🚶 Your visit

The wall is a ring: after the last painting comes the first one again. The room changes colour with the painting in front of you, and there is ambient sound if you turn it on.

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

If your device is set to reduce motion, the museum respects it.

## 🧠 How it works

It all starts with a photo of each painting. Python scripts straighten it, even out the light and split the painting into layers. Then [three.js](https://threejs.org) places each layer at its own depth and the camera travels through the frame.

```mermaid
flowchart LR
    photo["Photo of the painting"] --> flat["Straight canvas in neutral light"]
    flat --> layers["Cut-out layers"]
    flat --> strokes["Surroundings made from the paint itself"]
    layers --> world["3D world"]
    strokes --> world
    world --> museum["The museum"]
```

| Folder | Contents |
|---|---|
| `src/Experience/` | The museum: camera, walk, labels, sound and worlds |
| `src/shaders/` | The relief of the paint, the wall and the petals |
| `static/` | The paintings and the layers of each world |
| `paintings/` | The original photos and the corrected canvases |
| `tools/` | The scripts that prepare the paintings and their worlds |

The details of each painting are in [paintings.js](src/Experience/paintings.js), and what is inside them, in [worlds.js](src/Experience/worlds.js).
