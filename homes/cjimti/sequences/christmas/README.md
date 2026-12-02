# Christmas Classics

The Christmas occasion's own playlist (`christmas` in `pixelhome/occasions.py`): popular public-domain Christmas songs,
each at its real length, as light shows in classic Christmas colours, from vintage bulbs to modern. It replaced
Christmas Variety, whose pieces had original music, stories and spoken intros (epic #132). Messiah is a separate
playlist under the same occasion.

## About the work

Christmas songs everyone knows, played all the way through: the verses and choruses a performance would play, not a
clip. Every tune is in the public domain, from traditional carols to songs published before 1931, and every
arrangement is our own.

Half the songs are mainly red and green (Jingle Bells, We Wish You a Merry Christmas, O Christmas Tree, Good King
Wenceslas, Joy to the World, Hark! The Herald Angels Sing, God Rest Ye Merry Gentlemen, The Twelve Days of Christmas,
What Child Is This?, Away in a Manger, Ding Dong Merrily on High, The Holly and the Ivy, Good Christian Men, Rejoice,
Here We Come A-Wassailing, Up on the Housetop); the other half keep their own looks: icy white and blue for Carol of the Bells,
vintage multicolour bulbs for Deck the Halls, candlelight for Silent Night, gold and white for Angels We Have Heard on
High, royal blue, white and gold for O Come, All Ye Faithful, a gold star on a deep blue night for The First Noel, warm
white and gold for O Holy Night, purple, gold and amber for We Three Kings, midnight blue and silver for It Came Upon the
Midnight Clear, amber windows under the stars for O Little Town of Bethlehem, sea blue and white for I Saw Three Ships, Advent purple for
O Come, O Come, Emmanuel, sunrise amber for Go Tell It on the Mountain, snow white and ice blue for In the Bleak
Midwinter, candle gold for Once in Royal David's City. Each song has its own look, from vintage to modern: big old-fashioned C9 bulbs for Deck the Halls, a dashing sleigh for
Jingle Bells, rings ringing out from the porch for Carol of the Bells, the house dressed as a tree for O Christmas Tree.
No stories and no narration: just the song and the house playing along with it, note for note, each from its first
note.

## Where the music comes from

Every tune is public domain: traditional carols, and songs and hymns published long before 1931. Two play their
composer's own parts note for note: Leontovych's *Shchedryk* (1916), the tune behind Carol of the Bells, without the
English words, which are still in copyright; and Lowell Mason's *Antioch* with his own harmony, as he printed it in 1839,
for Joy to the World. The rest are our own arrangements of the tunes: Pierpont's *One Horse Open Sleigh* (1857), the
Welsh *Nos Galan*, the English West Country's We Wish You a Merry Christmas, Gruber's *Stille Nacht* (1818), the
German *O Tannenbaum*, *Tempus adest floridum* (1582) for Good King Wenceslas, the French *Gloria* for Angels We Have
Heard on High and *Adeste Fideles* for O Come, All Ye Faithful; then Mendelssohn's *Festgesang* (1840) for Hark! The
Herald Angels Sing, the traditional English tunes of The First Noel and God Rest Ye Merry, Gentlemen, Adam's *Cantique
de Noël* (1847), Austin's Twelve Days of Christmas (1909), Hopkins's We Three Kings (1857), *Greensleeves* for What
Child Is This?, Willis's *Carol* (1850) for It Came Upon the Midnight Clear, Redner's *St. Louis* (1868) and
Kirkpatrick's *Cradle Song* (1895) for Away in a Manger; then Arbeau's *Branle de l'Official* (1589) with Woodward's
words (1924) for Ding Dong Merrily on High, the English I Saw Three Ships, the Chipping Campden Holly and the Ivy (Sharp,
1911), *Veni Emmanuel* (Helmore, 1856), *In dulci jubilo* for Good Christian Men, Rejoice, the Yorkshire *Wassail Song*,
Hanby's Up on the House Top (1864), the spiritual Go Tell It on the Mountain as Hampton printed it (1909), Holst's
*Cranham* (1906) for In the Bleak Midwinter and Gauntlett's *Irby* (1849) for Once in Royal David's City. They are played on a sampled orchestra (the VSCO 2
Community Edition) with organ, piano, harp, glockenspiel, sleigh bells and tubular bells where a song wants them.

## The stage

Every piece is made for this house's roofline, not a generic string of lights. The porch is never dark for long: the
house has no other lights, so when a song leaves the porch runs completely unlit for more than two seconds, a dim glow on one pixel in five
comes up for anyone walking to the door, and goes when the song lights the porch again.

| place on the house | how the songs use it |
|--------------------|----------------------|
| **Left, Porch Front, Right** | the three runs that face the street: where the choruses ring, the wings striking and the far porch answering. |
| **Porch Left / Porch Right** | the runs that come forward from the porch to the street: falling and climbing figures, a song's warm voice. |
| **Side** | the left flank: the lit hall, the low voices, and the whole-house moments. |
| **the free end of Right** | where things enter: the sleigh arrives here. |
| **the centre of Porch Front** | where bells are struck and rings of light leave from, where stars hang, the top of the tree and the door that light comes in to. |

## How a song is made

1. Pick a public-domain tune (published before 1931, or traditional) and check the version is, too: some popular
   songs that sound old aren't (Winter Wonderland, Santa Claus Is Coming to Town, The Little Drummer Boy), and some
   carols are public domain only in their original form (Carol of the Bells without Wilhousky's 1936 words; I Heard
   the Bells on Christmas Day in Calkin's 1872 setting).
2. Write the arrangement in `<name>.notes` (Python for `scripts/shorthand.py`: pitches as they sound, durations in
   sixteenths; the file can build bars in loops, so verses are written once). Parts so far: `Mel`, `Har`, `Bass`, `Arp`,
   `Chd`, or the original's own voices (`S`, `A`, `T`, `B`; Mason's as `Mel`, `Alt`, `Ten`, `Bass`).
3. `uv run python scripts/shorthand.py <name>.notes <name>.musicxml` checks every bar adds up.
4. Time it with `scripts/score_excerpt.py <name>.musicxml 1-<last bar + 1> --tempo --part ...` into
   `<name>.score.json` (the commands are below; a range can start part-way into a bar, as the songs that begin on an
   upbeat do).
5. Mix it like a studio: `Orchestra(M, produced=True)`, and `o.bus(name, gain, kind)` for the score's own buses (piano,
   bells, sleigh bells), so every section gets its EQ, compression and reverb.
6. `render()` and `score()` read the notes from the excerpt (`pixelhome.ring.excerpt`, helpers in
   `pixelhome/carols.py`), so every light lands on its note. No `VOICEOVER`: the set has no spoken intros.
7. End `render()` with `porch_light()`: once the porch has been completely dark for two seconds, a dim glow on one porch pixel in five fades in until the
   song lights it again. Shorter dark moments stay as composed.

```sh
C=homes/cjimti/sequences/christmas
uv run python scripts/score_excerpt.py $C/carol_of_the_bells.musicxml 1-101 --tempo \
  --part S.=S:0 --part A.=A:0 --part T.=T:1 --part B.=B:1 \
  --source "Mykola Leontovych, Shchedryk (1916), SATB, transcribed from the score in Wikipedia's Shchedryk (song); public domain" \
  --act "Carol of the Bells (Shchedryk), Leontovych's four voices played three times" \
  --perf "Dotted crotchet = 112 as in the source; the last bar slowing to 72 and 36; fermatas doubled" \
  --out $C/carol_of_the_bells.score.json
uv run python scripts/score_excerpt.py $C/jingle_bells.musicxml 1-92 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 \
  --source "James Lord Pierpont, One Horse Open Sleigh (1857; 1859 edition), our arrangement; public domain tune" \
  --act "Jingle Bells: a four-bar vamp, two verses and choruses, the chorus in A flat, tag" \
  --perf "Crotchet = 196; the tag slowing to 180 and 150; fermatas doubled" \
  --out $C/jingle_bells.score.json
uv run python scripts/score_excerpt.py $C/deck_the_halls.musicxml 1-54 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 \
  --source "Welsh traditional tune Nos Galan, our arrangement; public domain tune" \
  --act "Deck the Halls: three verses (the third in G), tag" \
  --perf "Crotchet = 126; the tag slowing to 112 and 92; fermatas doubled" \
  --out $C/deck_the_halls.score.json
uv run python scripts/score_excerpt.py $C/we_wish_you.musicxml 1.6667-83 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 \
  --source "English West Country traditional tune, our arrangement; public domain tune" \
  --act "We Wish You a Merry Christmas: five verses with the refrain, the fifth in A" \
  --perf "Crotchet = 144; the last bars slowing to 126 and 100; fermatas doubled" \
  --out $C/we_wish_you.score.json
uv run python scripts/score_excerpt.py $C/silent_night.musicxml 1-40 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Arp.=Arp:1 \
  --source "Franz Xaver Gruber, Stille Nacht (1818), our arrangement; public domain tune" \
  --act "Silent Night: three verses, the third in C, tag" \
  --perf "Dotted crotchet = 44; the tag slowing to 37 and 31; fermatas doubled" \
  --out $C/silent_night.score.json
uv run python scripts/score_excerpt.py $C/o_christmas_tree.musicxml 1.8333-50 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 \
  --source "German folk tune O Tannenbaum (1824), our arrangement; public domain tune" \
  --act "O Christmas Tree: two verses, a music-box verse, the third verse in A" \
  --perf "Crotchet = 84; the last bars slowing to 72 and 60; fermatas doubled" \
  --out $C/o_christmas_tree.score.json
uv run python scripts/score_excerpt.py $C/good_king_wenceslas.musicxml 1-87 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 \
  --source "Tempus adest floridum (Piae Cantiones, 1582), our arrangement; public domain tune" \
  --act "Good King Wenceslas: five verses, the fifth in A" \
  --perf "Crotchet = 144; the last bars slowing to 120 and 96; fermatas doubled" \
  --out $C/good_king_wenceslas.score.json
uv run python scripts/score_excerpt.py $C/angels_we_have_heard.musicxml 1-65 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 \
  --source "French traditional carol Gloria (Les anges dans nos campagnes), our arrangement; public domain tune" \
  --act "Angels We Have Heard on High: three verses with the Gloria, the third in G" \
  --perf "Crotchet = 112; the last bars slowing to 100, 88 and 80; fermatas doubled" \
  --out $C/angels_we_have_heard.score.json
uv run python scripts/score_excerpt.py $C/o_come_all_ye_faithful.musicxml 1.75-63 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 \
  --source "Adeste Fideles (John Francis Wade, about 1744), our arrangement; public domain tune" \
  --act "O Come, All Ye Faithful: three verses, the third in A" \
  --perf "Crotchet = 104; the last bars slowing to 88 and 72; fermatas doubled" \
  --out $C/o_come_all_ye_faithful.score.json
uv run python scripts/score_excerpt.py $C/joy_to_the_world.musicxml 1-82 --tempo \
  --part Mel.=Mel:0 --part Alt.=Alt:0 --part Ten.=Ten:1 --part Bass=Bass:1 \
  --source "Lowell Mason, Antioch, The Modern Psalmist (Boston, 1839), No. 144, with Mason's harmony; public domain" \
  --act "Joy to the World: four verses, the fourth in E" \
  --perf "Crotchet = 96; the last bars slowing to 86, 76 and 66; fermatas doubled" \
  --out $C/joy_to_the_world.score.json
uv run python scripts/score_excerpt.py $C/hark_the_herald_angels.musicxml 1-66 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 \
  --source "Felix Mendelssohn, Festgesang (1840), as fitted to the hymn by W. H. Cummings (1856), our arrangement; public domain tune" \
  --act "Hark! The Herald Angels Sing: a fanfare on the refrain, three verses, the third in G" \
  --perf "Crotchet = 100; the last bars slowing to 88 and 72; fermatas doubled" \
  --out $C/hark_the_herald_angels.score.json
uv run python scripts/score_excerpt.py $C/god_rest_ye_merry.musicxml 1-82 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 \
  --source "English traditional tune (as printed by William Sandys, 1833), our arrangement; public domain tune" \
  --act "God Rest Ye Merry, Gentlemen: four bars of stamping, four verses, the fourth in F sharp minor" \
  --perf "Crotchet = 126; the last bars slowing to 112 and 92; fermatas doubled" \
  --out $C/god_rest_ye_merry.score.json
uv run python scripts/score_excerpt.py $C/the_first_noel.musicxml 1.6667-105 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 \
  --source "Traditional English carol, the tune as printed by Davies Gilbert (1823) and William Sandys (1833), checked against Stainer's Christmas Carols New and Old (1871); our arrangement; public domain tune" \
  --act "The First Noel: four verses with the refrain, the fourth in E, and the last line again as a tag" \
  --perf "Crotchet = 108; the tag slowing to 100, 88 and 72; fermatas doubled" \
  --out $C/the_first_noel.score.json
uv run python scripts/score_excerpt.py $C/o_little_town.musicxml 1.75-67 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 \
  --source "Lewis H. Redner, St. Louis (1868), checked against the score in Wikipedia's O Little Town of Bethlehem; our arrangement; public domain tune" \
  --act "O Little Town of Bethlehem: four verses, the fourth in G" \
  --perf "Crotchet = 84; the last bars slowing to 76 and 64; fermatas doubled" \
  --out $C/o_little_town.score.json
uv run python scripts/score_excerpt.py $C/twelve_days.musicxml 1.75-124 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 \
  --source "Frederic Austin, The Twelve Days of Christmas (Novello, 1909), the tune; our arrangement; public domain tune" \
  --act "The Twelve Days of Christmas: all twelve verses, Austin's flourish on the last five gold rings" \
  --perf "Crotchet = 138; the last five gold rings molto allargando (112, 84, 66); the last bar slowing to 124, 104 and 96; fermatas doubled" \
  --out $C/twelve_days.score.json
uv run python scripts/score_excerpt.py $C/we_three_kings.musicxml 1-173 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 \
  --source "John Henry Hopkins Jr., We Three Kings of Orient Are (1857), our arrangement; public domain tune" \
  --act "We Three Kings: the caravan, five verses with the refrain, the fifth in F sharp minor" \
  --perf "Crotchet = 90 (dotted crotchet = 60); each refrain's \"O\" held; the last bars slowing to 72 and 54; fermatas doubled" \
  --out $C/we_three_kings.score.json
uv run python scripts/score_excerpt.py $C/what_child_is_this.musicxml 1-54 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Arp.=Arp:1 \
  --source "Greensleeves (traditional English) with William Chatterton Dix's words (1865), as printed in 1870, our arrangement; public domain tune" \
  --act "What Child Is This?: two bars of harp, three verses with the refrain, the third in F sharp minor" \
  --perf "Dotted crotchet = 44; the last bars slowing to 40, 35 and 29; fermatas doubled" \
  --out $C/what_child_is_this.score.json
uv run python scripts/score_excerpt.py $C/away_in_a_manger.musicxml 1-56 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Arp.=Arp:1 \
  --source "William J. Kirkpatrick, Cradle Song (Around the World with Christmas, 1895), our arrangement; public domain tune" \
  --act "Away in a Manger: two bars of harp, three verses (the third in G), the last line again as a tag" \
  --perf "Crotchet = 66; the tag slowing to 62, 56 and 48; fermatas doubled" \
  --out $C/away_in_a_manger.score.json
uv run python scripts/score_excerpt.py $C/o_holy_night.musicxml 1-58 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 --part Arp.=Arp:1 \
  --source "Adolphe Adam, Cantique de Noel (1847), the voice part as printed by G. Schirmer (Social Evenings, 1871), our arrangement; public domain tune" \
  --act "O Holy Night: two bars in, two verses (the second a half step higher, in D flat), three bars out" \
  --perf "Crotchet = 64, the second verse 66, broadening to 58 at the first O night divine and 52 and 48 at the last; the out at 62 and 50; fermatas doubled" \
  --out $C/o_holy_night.score.json
uv run python scripts/score_excerpt.py $C/midnight_clear.musicxml 1-71 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 --part Arp.=Arp:1 \
  --source "Richard Storrs Willis, Carol (1850), the melody as in the score in Wikipedia's It Came Upon the Midnight Clear, our arrangement; public domain tune" \
  --act "It Came Upon the Midnight Clear: two bars in, four verses (the fourth in C), the last line again as a tag" \
  --perf "Dotted crotchet = 60; the tag slowing to 56, 52, 47 and 40; fermatas doubled" \
  --out $C/midnight_clear.score.json
uv run python scripts/score_excerpt.py $C/ding_dong_merrily.musicxml 1-56 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 --part Bel.=Bel:0 \
  --source "Branle de l'Official (Thoinot Arbeau, Orchesographie, 1589) as set to G. R. Woodward's words in The Cambridge Carol-Book (1924), the melody checked against the score in Wikipedia's Ding Dong Merrily on High; our arrangement; public domain tune" \
  --act "Ding Dong Merrily on High: four bars of bells and band, three verses with the Gloria (the third in A), Hosanna in excelsis again as a tag" \
  --perf "Crotchet = 120; the tag slowing to 112, 104 and 84; fermatas doubled" \
  --out $C/ding_dong_merrily.score.json
uv run python scripts/score_excerpt.py $C/three_ships.musicxml 1-93 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 --part Arp.=Arp:1 \
  --source "English traditional carol (William Sandys, Christmas Carols Ancient and Modern, 1833), the melody checked against the score in Wikipedia's I Saw Three Ships; our arrangement; public domain tune" \
  --act "I Saw Three Ships: four bars of the sea, Sandys's nine verses with a verse for the band and two bars of the sea between, the ninth in A, the last line again as a tag" \
  --perf "Dotted crotchet = 92; the tag slowing to 84, 76, 67 and 56; fermatas doubled" \
  --out $C/three_ships.score.json
uv run python scripts/score_excerpt.py $C/holly_and_ivy.musicxml 1.6667-107 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 --part Arp.=Arp:1 \
  --source "English traditional tune collected by Cecil Sharp at Chipping Campden (English Folk-Carols, 1911), checked against the score in Wikipedia's The Holly and the Ivy; our arrangement; public domain tune" \
  --act "The Holly and the Ivy: the refrain's last line on the organ, six verses with the refrain (the sixth in A), the last line again as a tag" \
  --perf "Crotchet = 112; the tag slowing to 104, 94 and 80; fermatas doubled" \
  --out $C/holly_and_ivy.score.json
uv run python scripts/score_excerpt.py $C/o_come_emmanuel.musicxml 1-26 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 --part Drn.=Drn:1 \
  --source "Veni Emmanuel as Thomas Helmore printed it (The Hymnal Noted, part II, 1856), checked against the score in Wikipedia's O Come, O Come, Emmanuel; our arrangement; public domain tune" \
  --act "O Come, O Come, Emmanuel: a drone, four verses (Emmanuel; Rod of Jesse; Dayspring; Key of David), the last ending on E major" \
  --perf "Minim = 76, in free rhythm, a line a bar; the last line slowing to 70, 60, 50 and 42" \
  --out $C/o_come_emmanuel.score.json
uv run python scripts/score_excerpt.py $C/good_christian_men.musicxml 1-59 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 --part Bel.=Bel:0 \
  --source "In dulci jubilo (Piae Cantiones, 1582) as fitted to John Mason Neale's words (1853), the tune as printed in Bramley and Stainer, Christmas Carols New and Old (about 1871), No. 8; our arrangement; public domain tune" \
  --act "Good Christian Men, Rejoice: four bars of bells, three verses (the third in G), the last line again as a tag" \
  --perf "Dotted crotchet = 67; the tag slowing to 56 and 44; fermatas doubled" \
  --out $C/good_christian_men.score.json
uv run python scripts/score_excerpt.py $C/wassailing.musicxml 1-92 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 \
  --source "Yorkshire Wassail Song, as printed in Stainer and Bramley, Christmas Carols New and Old (Novello, about 1871), No. XXXVII, our arrangement; public domain tune" \
  --act "Here We Come A-Wassailing: four bars of the band, four verses with the refrain (the fourth in F), the last line again as a tag" \
  --perf "Verse in 6/8 at dotted crotchet = 100, refrain in 4/4 at minim = 96; the tag slowing to 84 and 66; fermatas doubled" \
  --out $C/wassailing.score.json
uv run python scripts/score_excerpt.py $C/up_on_the_housetop.musicxml 1-60 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 \
  --source "Benjamin R. Hanby, Santa Claus (Up on the House Top, 1864), as printed in Chapel Gems for Sunday Schools (Root & Cady, 1866), our arrangement; public domain tune" \
  --act "Up on the Housetop: four bars of sleigh bells, three verses with the chorus, the third in G, the last line again as a tag" \
  --perf "Crotchet = 72 (2/4, Allegretto); the tag slowing to 64 and 54; fermatas doubled" \
  --out $C/up_on_the_housetop.score.json
uv run python scripts/score_excerpt.py $C/go_tell_it.musicxml 1-70 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 \
  --source "African American spiritual, the tune as printed in Religious Folk Songs of the Negro as Sung on the Plantations (Hampton, 1909), p. 174, our arrangement; public domain tune" \
  --act "Go Tell It on the Mountain: two bars in, the refrain, three verses each with the refrain, the last refrain again in G, tag" \
  --perf "Crotchet = 108; the tag slowing to 96 and 80; fermatas doubled" \
  --out $C/go_tell_it.score.json
uv run python scripts/score_excerpt.py $C/bleak_midwinter.musicxml 1-68 --tempo \
  --part Mel.=Mel:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 --part Arp.=Arp:1 \
  --source "Gustav Holst, Cranham (The English Hymnal, 1906), the tune as in the public-domain engraving at the Christian Classics Ethereal Hymnary (hymnary.org); our arrangement; public domain tune" \
  --act "In the Bleak Midwinter: two bars in, four verses (the third hushed, the fourth in G)" \
  --perf "Crotchet = 72; the last line slowing to 66, 60, 54 and 48; fermatas doubled" \
  --out $C/bleak_midwinter.score.json
uv run python scripts/score_excerpt.py $C/royal_davids_city.musicxml 1-62 --tempo \
  --part Mel.=Mel:0 --part Des.=Des:0 --part Har.=Har:0 --part Bass=Bass:1 --part Chd.=Chd:1 \
  --source "Henry John Gauntlett, Irby (1849), the tune as in the score in Wikipedia's Once in Royal David's City, checked against hymnary.org; our harmony and descant; public domain tune" \
  --act "Once in Royal David's City: the first verse a solo, then verses 2, 4, 5 and 6 with organ and orchestra, our descant over the last" \
  --perf "Crotchet = 72 for the solo, 76 from the second verse; the last bars slowing to 66 and 58; fermatas doubled" \
  --out $C/royal_davids_city.score.json
```

## The songs

| code | song | tune | length | look |
|------|------|------|-------:|------|
| CH01 | Carol of the Bells | Leontovych, *Shchedryk* (1916) | 1:51 | icy rings struck at the porch |
| CH02 | Jingle Bells | Pierpont, *One Horse Open Sleigh* (1857) | 1:55 | a sleigh dashing along the roofline |
| CH03 | Deck the Halls | Welsh, *Nos Galan* | 1:46 | vintage C9 bulbs decked run by run |
| CH04 | We Wish You a Merry Christmas | English West Country traditional | 1:46 | party bulbs, comets and fireworks |
| CH05 | Silent Night | Gruber, *Stille Nacht* (1818) | 1:54 | candlelight and a star over the porch |
| CH06 | O Christmas Tree | German, *O Tannenbaum* | 1:48 | the house dressed as a tree |
| CH07 | Good King Wenceslas | *Tempus adest floridum* (1582) | 2:28 | footprints in the snow |
| CH08 | Angels We Have Heard on High | French, *Gloria* | 2:23 | angels gathering on the house, a comet on every Gloria |
| CH09 | O Come, All Ye Faithful | Wade, *Adeste Fideles* (about 1744) | 2:28 | a procession coming in to the porch |
| CH10 | Joy to the World | Mason, *Antioch* (1839) | 1:46 | comets, rings and fireworks |
| CH11 | Hark! The Herald Angels Sing | Mendelssohn, *Festgesang* (1840), arr. Cummings (1856) | 2:39 | herald fanfares from the porch, every Glory a gold burst |
| CH12 | The First Noel | English traditional (Gilbert 1823, Sandys 1833) | 2:56 | a gold star over the porch on a deep blue night, every Noel ringing out from it |
| CH13 | God Rest Ye Merry, Gentlemen | English traditional (Chappell, 1855) | 2:38 | stamping chases and bursts of comfort and joy |
| CH14 | O Holy Night | Adam, *Cantique de Noël* (1847; Schirmer, 1871) | 3:47 | candlelight growing to a white and gold blaze |
| CH15 | The Twelve Days of Christmas | Austin's tune (Novello, 1909) | 3:17 | every gift counted out along the house, gold rings ringing out |
| CH16 | We Three Kings | Hopkins, *We Three Kings of Orient Are* (1857) | 3:00 | three kings riding to a star over the porch |
| CH17 | What Child Is This? | *Greensleeves*, with Dix's words (1865) | 2:31 | twinkling holly, swells rising from the porch |
| CH18 | It Came Upon the Midnight Clear | Willis, *Carol* (1850) | 2:24 | angels gliding under a midnight-blue sky of silver stars |
| CH19 | O Little Town of Bethlehem | Redner, *St. Louis* (1868) | 3:11 | amber windows lit one by one under slow stars, the everlasting light rising from the porch |
| CH20 | Away in a Manger | Kirkpatrick, *Cradle Song* (1895) | 2:35 | soft red and green bulbs rocking, stars over the porch |
| CH21 | Ding Dong Merrily on High | Arbeau, *Branle de l'Official* (1589), Woodward's words (1924) | 1:56 | red and green bells swinging, every Gloria a peal running the roofline |
| CH22 | I Saw Three Ships | English traditional (Sandys, 1833) | 2:04 | three white-sailed ships over a rolling blue sea, gold on the crests every Christmas morning |
| CH23 | The Holly and the Ivy | English traditional, Chipping Campden (Sharp, 1911) | 2:53 | dark green ivy creeping along the house, red berries popping, the rising sun gold from the porch |
| CH24 | O Come, O Come, Emmanuel | *Veni Emmanuel*, Helmore's *Hymnal Noted* (1856) | 3:58 | Advent candles lit one a verse in purple and deep blue, every Rejoice blooming gold and white from the porch |
| CH25 | Good Christian Men, Rejoice | *In dulci jubilo* (*Piae Cantiones*, 1582; Stainer, 1871) | 1:50 | bouncing bells, chases and rings in red and green, a burst for every News!, Joy! and Peace! |
| CH26 | Here We Come A-Wassailing | Yorkshire *Wassail Song* (Stainer & Bramley, about 1871) | 1:48 | lantern carollers walking house to house, every refrain a red and green burst |
| CH27 | Up on the Housetop | Hanby, *Up on the House Top* (1864; Root & Cady, 1866) | 1:42 | a sleigh landing on the roof, reindeer hooves clicking along it, a comet down the chimney |
| CH28 | Go Tell It on the Mountain | African American spiritual (Hampton, *Religious Folk Songs of the Negro*, 1909) | 2:39 | the porch a mountain, the news shouted from its peak in waves of sunrise amber and gold |
| CH29 | In the Bleak Midwinter | Holst, *Cranham* (*The English Hymnal*, 1906) | 3:55 | snow drifting and frost growing in white and ice blue, the house turning gold for "give my heart" |
| CH30 | Once in Royal David's City | Gauntlett, *Irby* (1849) | 3:24 | one candle growing into a procession of candles and lanterns and a gold blaze |

About 76 minutes in all, in three sets of ten: CH01–CH10 (about 21 minutes), CH11–CH20 (about 29) and CH21–CH30
(about 26). Melodies checked
against scores: Shchedryk, Joy to the World, Silent Night, O Tannenbaum, Angels We Have Heard on High and O Come, All Ye
Faithful against the scores in their English Wikipedia articles (read 2026-11-30); Jingle Bells, Deck the Halls, We Wish
You a Merry Christmas and Good King Wenceslas written from the standard tunes. Of the second ten (read 2026-12-01): Hark!
The Herald Angels Sing, God Rest Ye Merry Gentlemen (the familiar tune, Chappell 1855), O Little Town of Bethlehem, We
Three Kings, Away in a Manger and It Came Upon the Midnight Clear against the scores in their English Wikipedia
articles; The First Noel against Stainer's *Christmas Carols New and Old* (1871); What Child Is This? against the 1870
printing; O Holy Night against Schirmer's 1871 edition; The Twelve Days of Christmas against Austin's 1909 tune. Of the third ten (read
2026-12-01): Ding Dong Merrily on High, I Saw Three Ships, The Holly and the Ivy, O Come, O Come, Emmanuel and Once in
Royal David's City against the scores in their English Wikipedia articles; Good Christian Men, Rejoice and Here We Come
A-Wassailing against Stainer and Bramley's *Christmas Carols New and Old* (about 1871); In the Bleak Midwinter against
the public-domain engraving of *Cranham* at the Christian Classics Ethereal Library; Go Tell It on the Mountain against
Hampton's 1909 print (the 1940 verses by John W. Work II are not used); Up on the Housetop against Hanby's tune as Root &
Cady printed it in 1866, which differs in a few bars from the version sung today (the earliest printing of that version we found is from 1935).
