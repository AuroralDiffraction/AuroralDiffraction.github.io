---
title: "Image Analyzer Tool"
date: 2026-12-23
description: "A Windows desktop tool for looking at image sensor data: dark-frame calibration, noise measurement, an ISP-style processing pipeline and a hyperspectral workspace."
status: "Active"
featured: true
weight: 3
tech: ["C++", "Qt 6", "CMake", "MATLAB .mat", "TIFF", "ENVI", "Hyperspectral"]
links:
  - name: GitHub
    url: "https://github.com/AuroralDiffraction/ImageAnalyzerTool"
    icon: github
  - name: Downloads
    url: "https://github.com/AuroralDiffraction/ImageAnalyzerTool/releases"
    icon: link
cover:
  image: "cover.jpg"
  alt: "Image Analyzer Tool in its dark theme, showing generated sample frames of a circuit board: light frames, dark frames and the calibrated result side by side"
---

Image Analyzer Tool opens stacks of raw sensor frames, subtracts the dark frames and measures the noise.
Drop a MATLAB `.mat` file or a set of TIFF, PNG or JPEG images onto a panel, and the image, its histogram
and its statistics appear. MATLAB doesn't need to be installed.

> [!NOTE]
> The pictures in these screenshots are computer-generated samples, for demonstration only. They are rendered scenes with simulated sensor noise, not photos or data from a real sensor.

The source code and full documentation are on [GitHub](https://github.com/AuroralDiffraction/ImageAnalyzerTool).

## Dark-frame calibration

Load light frames on the left and dark frames in the middle. The panel on the right shows each light frame
minus the mean of the dark frames.

![Light frames, dark frames and calibrated frames in three panels](calibration.jpg "Subtracting the dark frames removes the column stripes, the hot pixels and the glow in the bottom right corner. Generated sample.")

- **Mean, Std and Noise** are shown under every panel in DN. Noise is the RMS temporal noise of the whole stack, so it needs more than one frame.
- **Linked views.** The three images zoom and pan together, and hovering shows the pixel value.
- **Single frame or mean.** Step through the stack, or show the average of all frames.
- **Exports.** Save the data as `.mat` or the image as PNG, or copy the image to the clipboard with its histogram and statistics.

If you only have one image or stack, a tab can show a single panel instead.

![A single image filling the tab, with its histogram and statistics](single.jpg "Single image mode. Generated sample.")

## Processing pipeline

Every panel has its own pipeline, with the stages a camera's image signal processor applies to monochrome
data. Each stage is a node you can switch on or bypass, and everything is off until you turn it on.

![The processing pipeline, with defect pixel correction, denoising and tone mapping turned on](pipeline.png "Three stages turned on: defect pixels, denoising and tone mapping. The selected stage's settings are shown underneath.")

The stages run in this order:

{{< specs >}}
Black level | Fixed or automatic
Defect pixels | Neighbour min / max, median threshold
Defect rows and columns | Line replacement, destriping
Digital gain | Manual or automatic
Denoise | Bilateral, guided, non-local means, median, Gaussian
Dynamic range compression | Local, log curve, gamma curve
Tone mapping | Nine methods, including CLAHE, plateau equalisation and exposure fusion
Detail enhancement | Base / detail boost, multi-scale
Sharpening | Unsharp mask, Laplacian
Output quantisation | 8, 6 or 4 bits, with dither
{{< /specs >}}

**A/B** puts a divider on the image, with the original on the left and the processed version on the right.

![A/B comparison of a calibrated frame before and after processing](ab.jpg "A calibrated frame before (A) and after (B) processing, which brings out the books and the test card in the shadows. Generated sample.")

## Hyperspectral workspace

Version 0.5.0 added a workspace for snapshot sensors with a 4 × 4 Fabry-Perot filter mosaic. It turns the
raw mosaic into a 16-band cube and lets you explore the spectra.

- **Mosaic to cube.** Plain sub-sampling, sub-sampling with the bands registered to each other, or full-resolution demosaicking (bilinear or PPID).
- **Correction.** Dark and white reference frames, and a spectral correction calculated from the sensor's measured response.
- **Colour.** An sRGB image reconstructed from the 16 bands and the spectral response.
- **Spectra.** Click a pixel or drag over an area to plot and keep its spectrum.
- **Analysis.** Principal components, k-means classes, spectral angle matching and band formulas, in up to four linked views.
- **Exports.** ENVI, `.mat` or multi-page TIFF.

## Try it

1. Download the zip from the [releases page](https://github.com/AuroralDiffraction/ImageAnalyzerTool/releases), unzip it and run `ImageAnalyzerTool.exe`. Keep the files next to it in the same folder.
2. The interface starts in Chinese. For English, open **文件 → 设置…** (Ctrl+,), choose the language and restart.
3. For a small set of simulated test frames, get `light_frames.mat` and `dark_frames.mat` from the [`examples` folder](https://github.com/AuroralDiffraction/ImageAnalyzerTool/tree/main/examples). Switch the tab to three panels at the top right, then drop each file onto its panel.

Windows may warn about an unsigned app; **More info → Run anyway** starts it. You can also open files from
the command line:

```powershell
.\ImageAnalyzerTool.exe --light light_frames.mat --dark dark_frames.mat
```

## Formats and limits

{{< specs >}}
Platform | 64-bit Windows
Image input | `.mat` (`-v6`, `-v7`), TIFF, PNG, JPEG
Hyperspectral input | Raw mosaic, ENVI, `.mat` cube
Interface | Chinese and English, light and dark themes
{{< /specs >}}

- MATLAB `-v7.3` files aren't supported yet. Save them again with `-v7`, which allows up to 2 GB per variable.
- Only the first page of a multi-page TIFF is read.
- Colour images are converted to grey.
