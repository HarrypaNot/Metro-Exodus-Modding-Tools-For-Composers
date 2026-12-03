# Metro Exodus Modding Tools For Composers v1.0

Copyright © 2026 HarrypaNot Production. All rights reserved.

This project is an independent fan-made development and is not affiliated with or endorsed by 4A Games or Deep Silver.
All rights to the names and trademarks used belong to their respective owners.

This project consists of a suite of three standalone applications designed to extract Metro Exodus resources, 
prepare audio replacements, and build/install modifications.

##License

This project is licensed under the Mozilla Public License 2.0 (MPL-2.0).

## Who Is It For?

This software is primarily intended for composer enthusiasts, sound designers, audio engineers,
and audio production specialists who, like myself, have the skills required to handle the entire
audio production workflow: from composition, arrangement, and sound design to mixing, mastering,
and the technical preparation of audio assets for subsequent integration into the game.

The project was originally conceived not merely as a set of tools for creating music modifications,
but also as a kind of educational environment for independently exploring game music production — essentially, 
a form of reverse engineering of the original game's music production pipeline.

The idea is simple: study how music works in your favourite game — break down its compositional structure,
arrangement, the principles behind its adaptive music system, and the logic governing interactions
between different musical states — and then try to reproduce this approach using your own material.

This allows you to go through virtually the entire creative and technical workflow:

• Study the original musical material, its technical specifications, structure, dynamics, and organizational principles.
• Understand the structure of adaptive music and the relationships between its states:
Ambient/Tension/Action, their respective functions, and how they behave within the game environment.
• Create your own musical elements and prepare them according to the requirements of the game's audio pipeline
and the specified technical parameters.
• Integrate your audio material into the game project and test how it interacts with in-game events.
• Compare the results with the original, identify shortcomings, and refine your own production
through an iterative workflow.

At the same time, there is absolutely no need to aim for an exact reproduction of the original developers' solutions. 
You can use the knowledge and techniques you've acquired as a starting point for your own experiments,
explore alternative approaches to adaptive music design, and develop your individual creative style.

## Technical Features

	**ExtractionTool (v1.0)** — scans the game's `.vfx` archives, categorizes resources by type,
allows you to search and filter them, export selected files, and preview audio using an external media player.

	**ConversionTool (v1.0)** — analyzes original and replacement audio files using FFprobe/FFmpeg,
automatically matches files by name (regardless of file extension), performs two-pass loudness normalization, 
and saves the results as `.vba` files (OGG/Vorbis container). Generates analysis reports and final output analysis.

	**InceptionTool (v1.0)** — uses export metadata and prepared `.vba` files to create `.vfx`/`.vfs0` patches,
installs them into the game directory with automatic backups, and provides functionality for restoring original files.

The interfaces support both Russian and English, with dark and light themes available.

## Requirements

• Python 3 with `tkinter` installed.
• `github.com/cobaltmods/CobaltMetroModTools` — required for reading and building game archives.
• **FFmpeg** and **FFprobe** — required for audio analysis and conversion. Specify the paths to their
executable files in the ExtractionTool settings.
• Access to the installed Metro Exodus game directory, with read/write permissions for the relevant folders.

## Recommended Workflow

1. Launch `ExtractionTool.py`.
2. Specify the paths to Metro Exodus and the Cobalt Metro Mod Tools directory. If necessary, also configure FFmpeg,
FFprobe, and your external audio player.
3. Scan the archives, select the required resources, and export them. The export process creates
an `Exported_Resources` directory containing an `Exported_Resources_Metadata.txt` file with the information
required for subsequent mod building.
4. Place your replacement audio files in a separate directory. File names must match the names of the resources
being replaced (regardless of file extension). Launch `ConversionTool.py`, analyze the original
and replacement files, verify the matches, and perform the conversion using the required settings.
5. Launch `InceptionTool.py`. Build your mod and then install it into the game.
6. To restore the original files, use **"Restore Original Files"** in InceptionTool.

## Files and Directories

• `Exported_Resources/` — extracted resources and export metadata.
• `Converted_Resources/` — converted audio replacement files (`.vba`).
• `Reports/` — analysis and conversion reports.
• `Built_Mods/` — built mod files and build manifests.
• `.metro_mod_backups/` — backups of game files and installation manifests.
• `settings.json` — application settings stored in the user's configuration directory.

## Important Notes

- `ConversionTool` and `InceptionTool` share the settings file created by ExtractionTool.
On the first launch, open ExtractionTool first and save the settings.