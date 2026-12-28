# Midnight

One show (`MN01`): the last five minutes of the year, zero on the stroke of twelve, and four minutes after it. It plays twice on
December 31: at 9 pm for New York's midnight, so that children get one, and at midnight here. Ticket: #206.

## About the work

For five minutes the house is a clock. A run of the roof fills with gold every minute, and in the last ten seconds a tenth of the
house goes dark on every count, from the outer ends in, until there is one light over the door. Then there is none, and then
it is next year.

## Keeping time with the clock

- The music is at 120, so a bar is two seconds. Zero is `LEAD + 300` seconds into the file.
- `homes/cjimti/schedule.py` starts the show with `at='HH:MM:SS'`, and FPP's own scheduler starts it on that second, cutting off
  whatever was playing (`scripts/fpp_sync.py` gives it a schedule entry of its own).
- `LEAD` is there for the player: it starts a scheduled playlist a moment after the second. The start time in the schedule plus
  that delay plus `LEAD` plus 300 has to come to 12:00:00. The delay is measured on the player, at a real scheduled change.
- If `LEAD` changes, render the music again (`uv run --group audio python -m pixelhome music MN01`).
