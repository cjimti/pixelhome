"""When the house plays what. The build turns this into the show times on the Live page (data/schedule.json), and
scripts/fpp_sync.py writes the same nights into FPP's scheduler, so the times people read are the times it plays.

The house is never dark: the `day` loops run from DAY[0] until DAY[1], the `late` loops from then until the shows,
and again after them until DAY[0] the next morning. Clock times, not sunset, so the times can be published.

A night's `program` starts at `shows` and runs its steps in order, each straight after the last:
  dict(sets=[playlist, ...])                    those sets, once each
  dict(rotation=[playlist, ...], until='HH:MM')  the playlists take turns until the next set would end past `until`
  dict(repeat=playlist, until='HH:MM')           one set back to back, no intermissions, as often as fits before `until`
  dict(sets=[playlist], opener=sequence id)       that set, opened by one show played straight before it
  dict(show=sequence id, at='HH:MM', until='HH:MM') one show over and over until `until` (past midnight as '25:00'),
                                                from `at` if given, cutting short whatever was on
  dict(show=sequence id, at='HH:MM')             one show, once, starting on the clock; the late loops fill the gap before it
A set is a playlist's shows, each after its spoken intro; every set but the night's first (and a `repeat`) comes after its own
five-minute intermission (an opener plays after it). `note` labels a step's sets on the Live page ('Early show').
With `each_night`, the nights take its entries in turn, and '{each}' in a step stands for that night's (a playlist,
or anything else a step names, such as part of a sequence id).
"""

TIMEZONE = 'America/Los_Angeles'
DAY = ('07:00', '16:30')
FAMILY = ['thanksgiving', 'chef-charlie']   # November's family sets, round again between the night's bigger sets

# New Year's only, back to back: the set is eleven minutes, too short for five-minute intermissions
NEW_YEARS_NIGHT = [dict(repeat='new-years', until='23:30', note='All evening')]


NIGHTS = [
    # the night before Halloween: loops only (the schedule started partway through it)
    dict(dates=('2026-10-30', '2026-10-30'), shows='18:00', day='daytime', late='halloween', program=[]),
    # Halloween night: the two Halloween sets take turns until midnight
    dict(dates=('2026-10-31', '2026-10-31'), shows='18:00', day='daytime', late='halloween',
         program=[dict(rotation=['halloween', 'nightmare'], until='24:00')]),
    # The Ring: an opera a night, round the cycle every four nights, an early show and a late show with the
    # Thanksgiving sets taking turns in between; Elijah straight after the early show (the first three nights, as
    # they played)
    dict(dates=('2026-11-01', '2026-11-03'), shows='17:30', day='daytime', late='thanksgiving',
         each_night=['das-rheingold', 'die-walkure', 'siegfried'],
         program=[dict(sets=['{each}'], note='Early show'),
                  dict(sets=['elijah']),
                  dict(rotation=['thanksgiving', 'chef-charlie'], until='20:30'),
                  dict(sets=['{each}'], note='Late show')]),
    # From then on every night has the same shape: the family sets (Thanksgiving and Chef Charlie) lead, and come
    # round again between the night's early show, Elijah and its late show.
    # The Ring carrying on from Götterdämmerung (the two nights as they played)
    dict(dates=('2026-11-04', '2026-11-05'), shows='17:30', day='daytime', late='thanksgiving',
         each_night=['gotterdammerung', 'das-rheingold'],
         program=[dict(sets=FAMILY),
                  dict(sets=['{each}'], note='Early show'),
                  dict(sets=FAMILY),
                  dict(sets=['elijah']),
                  dict(sets=FAMILY),
                  dict(sets=['{each}'], note='Late show')]),
    # The Ring through the eve of Hanukkah, the cycle starting over from Das Rheingold
    dict(dates=('2026-11-06', '2026-11-23'), shows='17:30', day='daytime', late='thanksgiving',
         each_night=['das-rheingold', 'die-walkure', 'siegfried', 'gotterdammerung'],
         program=[dict(sets=FAMILY),
                  dict(sets=['{each}'], note='Early show'),
                  dict(sets=FAMILY),
                  dict(sets=['elijah']),
                  dict(sets=FAMILY),
                  dict(sets=['{each}'], note='Late show')]),
    # A dance party: Disco Party from 9:09 pm until 1 am, cutting the night short (as it played)
    dict(dates=('2026-11-24', '2026-11-24'), shows='17:30', day='daytime', late='thanksgiving',
         program=[dict(sets=FAMILY),
                  dict(sets=['siegfried'], note='Early show'),
                  dict(sets=FAMILY),
                  dict(sets=['elijah']),
                  dict(show='other/disco-party', at='21:09', until='25:00', note='Dance party')]),
    dict(dates=('2026-11-25', '2026-11-30'), shows='17:30', day='daytime', late='thanksgiving',
         each_night=['gotterdammerung', 'das-rheingold', 'die-walkure', 'siegfried'],
         program=[dict(sets=FAMILY),
                  dict(sets=['{each}'], note='Early show'),
                  dict(sets=FAMILY),
                  dict(sets=['elijah']),
                  dict(sets=FAMILY),
                  dict(sets=['{each}'], note='Late show')]),
    # The Christmas season from December 1, the Ring done: shows from 5 pm, Christmas Classics twice to open and
    # twice to close, once in the middle, Messiah between. Hanukkah's loop keeps the house lit late until Christmas has
    # loops of its own (#137).
    dict(dates=('2026-12-01', '2026-12-03'), shows='17:00', day='daytime', late='hanukkah',
         program=[dict(sets=['christmas']),
                  dict(sets=['christmas']),
                  dict(sets=['messiah'], note='Early show'),
                  dict(sets=['christmas']),
                  dict(sets=['messiah'], note='Late show'),
                  dict(sets=['christmas']),
                  dict(sets=['christmas'])]),
    # Hanukkah, eight nights: Judas Maccabaeus opened by that night's candle-lighting in place of the first Messiah
    dict(dates=('2026-12-04', '2026-12-11'), shows='17:00', day='daytime', late='hanukkah',
         each_night=['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth'],
         program=[dict(sets=['christmas']),
                  dict(sets=['christmas']),
                  dict(sets=['judas-maccabaeus'], opener='hanukkah/the-{each}-night', note='Early show'),
                  dict(sets=['christmas']),
                  dict(sets=['messiah'], note='Late show'),
                  dict(sets=['christmas']),
                  dict(sets=['christmas'])]),
    # Christmas nights again after Hanukkah, through the day after Christmas (which the schedule first left dark)
    dict(dates=('2026-12-12', '2026-12-26'), shows='17:00', day='daytime', late='hanukkah',
         program=[dict(sets=['christmas']),
                  dict(sets=['christmas']),
                  dict(sets=['messiah'], note='Early show'),
                  dict(sets=['christmas']),
                  dict(sets=['messiah'], note='Late show'),
                  dict(sets=['christmas']),
                  dict(sets=['christmas'])]),
    # The nights before New Year's: the New Year's set, all evening
    dict(dates=('2026-12-27', '2026-12-30'), shows='17:00', day='daytime', late='new-years',
         program=NEW_YEARS_NIGHT),
    # New Year's Eve: the countdown on the clock twice, for New York's midnight at 9 pm and for ours. The show is 302 s
    # before zero (homes/cjimti/sequences/midnight/README.md)
    dict(dates=('2026-12-31', '2026-12-31'), shows='17:00', day='daytime', late='new-years',
         program=[dict(repeat='new-years', until='20:54:58', note='Back to back'),
                  dict(show='midnight/midnight', at='20:54:58', note="New York's midnight"),
                  dict(repeat='new-years', until='23:54:58', note='Back to back'),
                  dict(show='midnight/midnight', at='23:54:58', note='The countdown'),
                  # the party runs to 3 am, then the all-night loop as usual
                  dict(repeat='new-years', until='27:00', note='Until 3 am')]),
    # The first week of January, to Twelfth Night
    dict(dates=('2027-01-01', '2027-01-06'), shows='17:00', day='daytime', late='new-years',
         program=NEW_YEARS_NIGHT),
]
