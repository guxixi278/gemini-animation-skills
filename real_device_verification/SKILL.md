# Build Acceptance Verification

## Freeze the asset manifest before dispatch

- List every user supplied original the build must use, with its source path or attachment handle and every surface where it must appear, such as avatar, room, map, card, or sticker panel.

- Mark each listed original as use as supplied, crop only, or redraw allowed, and treat an unmarked original as use as supplied.

- Send the manifest with the build request and require the builder to report any asset it could not load, download, or place.

- Stop the round and report the missing asset when an original cannot be used, and never let a generated lookalike, placeholder, or redrawn substitute take its place silently.

## Check every surface against the originals

- Open the finished build yourself and compare each manifest surface against its original, one character or item at a time, before you relay a completion report.

- Check counts as well as likeness, including hands, blank or missing areas, wrong forms for the location, and image and label mismatches.

- Treat a builder report of landed or done as a claim to verify, and keep accepted modules frozen while you check the current one or two modules only.

- Name every surface you could not inspect as untested in your report, and do not call the round accepted until the user has seen the surfaces only they can judge.

## Test on the exact target before you report

- Name the exact device and input path the user will use before you test anything, such as a phone with touch and a joystick or a phone with a native key wrapper.

- Run the main flow on that device or on a build that runs on that device, and treat a desktop browser run as a different environment from the phone run.

- Dispatch every synthetic event to the exact target the real input uses, and check that the target supports every method the handler calls.

- Guard any handler that reads a property from its event target, because a target such as the window object may lack the method a normal element provides.

- Stop and fix the build when the real device shows no movement, even when a simulation passed, and change the input path itself before you test again.

## Report only what verification proved

- Report a build as working only after the manifest surfaces match their originals and the real device moved through the main flow, and name the surfaces, device, build version, and flow you checked.

- Label a simulation result as a simulation result, and keep it separate from a real device result in every report.

- Say plainly when you could not preverify a surface or a build, and name the exact check the user still needs to run.

- Ask the user for the verdict after you hand over a build you could not fully test, and treat their report as the verdict for that version.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Build a standalone offline version the user can open on the phone without a website, when the hosted version hides the real device behaviour.

- Add a visible status line to the build that shows the last input received and the input path in use, so a real device test can show whether input arrived at all.

- Keep one build version per test round, and change the version name when the code changes, so a real device result can never be attached to the wrong build.
