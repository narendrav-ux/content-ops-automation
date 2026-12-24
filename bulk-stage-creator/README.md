# Bulk stage creator

Video review tools often need one stage per episode. For a long show that means the same three clicks again and again.
This script does it from the browser console.

1. Open the project page.
2. Set `START_EP`, `END_EP` and `PREFIX` at the top of [create_stages.js](create_stages.js).
3. Press F12, open **Console**, paste the script and press Enter.

- Works with React and Vue forms, where setting `.value` alone does nothing.
- Stops at the first problem and prints the episode number to restart from.
- The button and box labels in the script match the tool I used. Change them for another tool.
