# Bilibili Video Publishing

## Check before you publish

- Confirm the exact title character by character, including any series prefix, the cover file, the zone, the tags, and the AI generated content declaration before any upload starts.

- Check manuscript management for an existing video with the same title before uploading, and treat a matching entry as a duplicate risk rather than a reason to upload again.

- Confirm whether a scheduled publish task is one time only, and check its current state before telling the user that a later scheduled run still exists as a fallback.

- Decide in advance whether the user wants to watch the work live, because a browser task opened in the current chat can show a watchable card while a browser started by a scheduled job may run in the background without one.

## Audit script quotes against the source record before approval

- List every quoted line, number, count and named result in the script, the storyboard and the intro, and check each one against the test record or source file before you send anything for approval.

- Quote only wording that appears verbatim in the record, and keep the speaker, the question and the result attached to each quote so a line cannot drift to another model or test.

- Treat a count as unverified when the record notes the point without a number and no screenshot survives, and drop the count or soften the wording until the user verifies it on their own device.

- Treat dialogue behind a login wall as unverifiable from memory, and recheck it on a logged in device or soften it rather than repeating the earlier wording as fact.

- Align the script, the storyboard and the intro on the same corrected wording, and name any quote you changed and the record line it now matches when you hand the script to the user.

- Never present a paraphrase, an on screen summary, or a guess as a spoken quote, and label on screen summary text as summary rather than dialogue.

## Publish through the browser and stop on file failure

- Carry the final video file, the final cover, the exact title, the zone, the tags, and the declaration into one browser task, and change nothing about that approved version during the task.

- Treat file supply as successful only when the upload page itself shows a file name or a progress indicator, and treat a tool report of attached file as unproven until that page evidence appears.

- Try the available upload controls and entries, wait long enough for the page to register the file, and refresh once if the page still shows no file selected.

- Stop the browser route after two failed file supply attempts, report the exact page state, and offer the app fallback instead of repeating the same supply step or asking the user to take over the file picker.

- Never ask the user to select a file from the agent machine path on their own device, because that file is not on their device and local file access from that browser may be blocked.

## Verify on the live page before you report

- Wait for audit and transcoding to reach a state where the video page opens, and report an upload as submitted only after the platform returns a video identifier and link.

- Read the published title back from the live video page character by character, including any series prefix, before repeating the title to the user.

- Check the cover, the zone, and the tags on the live page, and name any item that differs from the approved version instead of describing the publish as complete.

- Distinguish a live pending approval card from a history entry, and check the pending queue directly before claiming that an approval card is blocking the work.

## Use the app fallback and finish the comments

- Send the final video and cover to the user through the chat when the browser route stops, together with the exact title, zone, tags, and declaration to enter in the app.

- Ask the user for the video identifier or link after app submission, and verify that identifier in manuscript management before doing any follow up work.

- Post a pinned comment only after the comment area on the live video page is open, and confirm the pin by refreshing the page and seeing the pin marker before reporting the comment as pinned.

- Report a draft, a submitted upload, an audited video, and a live video with pinned comment as different states, and name the state that is actually verified at each step.

## Available connectors

- Use muse.connector_search to find other connectors and muse.skill_search to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with Custom Connectors and MCPs, or build a custom connector.

## Websites

- Use Bilibili Creator Center at member.bilibili.com for manuscript management, upload, audit status, and comment pinning. Carry the final files and the exact approved metadata into browser.browse and verify the video identifier, title, cover, and pin marker on the live pages there.

## Alternatives for better results

- Open a fresh browser task in the current chat when the user wants to watch, instead of relying on a scheduled task browser that may not be watchable.

- Publish through the app as soon as the browser file route has failed twice, instead of spending further attempts on the same upload control.

- Keep the browser attempt, the app fallback, and the comment step as separate verified stages, so a failure in one stage cannot be reported as a failure or a success in another stage.
