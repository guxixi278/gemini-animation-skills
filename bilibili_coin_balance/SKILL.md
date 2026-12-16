# Bilibili Coin Balance

## Treat a first zero as unloaded, not as empty

- Wait for the coin page to finish loading before you read the balance, and treat a zero that appears before the page loads as a placeholder rather than a real balance.

- Reload the coin page when the first reading is zero and the ledger shows a positive balance with no known spending since the last verified reading.

- Read the balance again only after the page shows a loaded figure, and never report a zero from an unloaded page as the balance.

- Check the figure beside the personal centre icon as a second reading when the coin page still shows zero after a reload.

- Read the balance with its fraction, because Bilibili coin balances can carry fractions and a rounded figure hides the true balance.

## Corroborate the balance against the ledger before you toss

- Carry the last verified balance and every coin tossed since then into the swim or review, and compute the expected balance before you open the coin page.

- Treat a loaded reading that matches the expected balance as verified and toss from it.

- Treat a loaded reading that contradicts the expected balance as unverified, reload once more, and report both figures with the mismatch instead of tossing from the contradicted figure.

- Ask the user to check the balance in the app only after a reload and a second reading still disagree with the ledger, not on the strength of an unloaded zero alone.

## Record the toss and the new balance

- Record the verified balance before the toss, the number of coins tossed, and the balance after the toss in the swim or review report.

- Check the arithmetic after a toss, because a balance that falls by exactly the number tossed confirms the earlier reading was real.

- Report a balance as unverified when no corroborated reading exists, and say which check is still missing instead of carrying an earlier figure forward as settled.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- [Bilibili](https://www.bilibili.com/) for the coin page and the personal centre. Carry the last verified balance and the toss count into `browser.browse` and verify the loaded balance figure there.

## Alternatives for better results

- Skip the toss for that video and keep the coin when no corroborated reading exists, instead of tossing from an unverified figure.

- Refresh a video figure that contradicts the ledger before you report it, because Bilibili pages can serve a stale figure that a refresh corrects.
