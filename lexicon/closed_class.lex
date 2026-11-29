# Closed-class words (Penn Treebank tags).
# Format: word TAG [feature=value ...] [lemma=...] [morph=...]
# Value sets use '|', e.g. agr=1sg|2sg. Defaults per tag: see src/lexicon.py.
#
# Agreement features
#   agr   person+number: 1sg 2sg 3sg 1pl 2pl 3pl
#   num   sg | pl (determiner-noun agreement)
#   count count | mass (which determiners a noun takes)
#   case  nom | acc
#   tense past | pres | fut
#   tmp   yes: determiner/adjective can begin a temporal NP ("every night", "last week")

# ---------------------------------------------------------------- DT
the        DT
a          DT   num=sg count=count init=c
an         DT   num=sg count=count init=v
this       DT   num=sg tmp=yes
that       DT   num=sg tmp=yes
these      DT   num=pl count=count tmp=yes
those      DT   num=pl count=count
every      DT   num=sg count=count tmp=yes
each       DT   num=sg count=count tmp=yes
some       DT
any        DT
no         DT
another    DT   num=sg count=count tmp=yes
either     DT   num=sg count=count
neither    DT   num=sg count=count
all        DT   num=pl|sg
both       DT   num=pl count=count
enough     DT
# quantifiers: PTB tags these JJ; quant=yes, they agree in number/count with the noun
much       JJ   num=sg count=mass quant=yes
many       JJ   num=pl count=count quant=yes
few        JJ   num=pl count=count quant=yes
several    JJ   num=pl count=count quant=yes
# ---------------------------------------------------------------- PDT
all        PDT
both       PDT  num=pl
half       PDT
such       PDT  num=sg
# ---------------------------------------------------------------- PRP
I          PRP  agr=1sg case=nom
me         PRP  agr=1sg case=acc
you        PRP  agr=2sg|2pl case=nom|acc
he         PRP  agr=3sg case=nom
him        PRP  agr=3sg case=acc
she        PRP  agr=3sg case=nom
her        PRP  agr=3sg case=acc
it         PRP  agr=3sg case=nom|acc
we         PRP  agr=1pl case=nom
us         PRP  agr=1pl case=acc
they       PRP  agr=3pl case=nom
them       PRP  agr=3pl case=acc
myself     PRP  agr=1sg case=acc
yourself   PRP  agr=2sg case=acc
himself    PRP  agr=3sg case=acc
herself    PRP  agr=3sg case=acc
itself     PRP  agr=3sg case=acc
ourselves  PRP  agr=1pl case=acc
yourselves PRP  agr=2pl case=acc
themselves PRP  agr=3pl case=acc
mine       PRP  agr=3sg|3pl case=nom|acc
yours      PRP  agr=3sg|3pl case=nom|acc
ours       PRP  agr=3sg|3pl case=nom|acc
theirs     PRP  agr=3sg|3pl case=nom|acc
# ---------------------------------------------------------------- PRP$
my         PRP$
your       PRP$
his        PRP$
her        PRP$
its        PRP$
our        PRP$
their      PRP$
# ---------------------------------------------------------------- WH words
who        WP   case=nom|acc
whom       WP   case=acc
what       WP   case=nom|acc
whose      WP$
which      WDT
what       WDT
when       WRB  wtype=time
where      WRB  wtype=loc
why        WRB  wtype=reason
how        WRB  wtype=manner|deg
# ---------------------------------------------------------------- MD
# tense: which time adverbs the modal is compatible with
will       MD   tense=fut
wo         MD   tense=fut       lemma=will       # wo n't
shall      MD   tense=fut
would      MD   tense=pres|fut
can        MD   tense=pres|fut
ca         MD   tense=pres|fut  lemma=can        # ca n't
could      MD   tense=past|pres|fut
may        MD   tense=pres|fut
might      MD   tense=pres|fut
must       MD   tense=pres|fut
should     MD   tense=pres|fut
'll        MD   tense=fut       lemma=will
# ---------------------------------------------------------------- auxiliaries
# be (also the copula): aux=be
be         VB   aux=be lemma=be
am         VBP  aux=be agr=1sg  lemma=be morph=be+s
'm         VBP  aux=be agr=1sg  lemma=be morph=be+s
are        VBP  aux=be agr=2sg|1pl|2pl|3pl lemma=be morph=be+s
're        VBP  aux=be agr=2sg|1pl|2pl|3pl lemma=be morph=be+s
is         VBZ  aux=be agr=3sg  lemma=be morph=be+s
's         VBZ  aux=be agr=3sg  lemma=be morph=be+s
was        VBD  aux=be agr=1sg|3sg lemma=be morph=be+ed
were       VBD  aux=be agr=2sg|1pl|2pl|3pl lemma=be morph=be+ed
been       VBN  aux=be lemma=be morph=be+en
being      VBG  aux=be lemma=be morph=be+ing
# have (perfect auxiliary): aux=have. Main verb "have" is in verbs.lex.
have       VB   aux=have lemma=have
# tense=perf: present perfect is compatible with "already"/"recently"/"today",
# but not with "yesterday" or "tomorrow"
have       VBP  aux=have tense=perf lemma=have
've        VBP  aux=have tense=perf lemma=have
has        VBZ  aux=have tense=perf lemma=have morph=have+s
had        VBD  aux=have lemma=have morph=have+ed
'd         VBD  aux=have lemma=have morph=have+ed
having     VBG  aux=have lemma=have morph=have+ing
# do (do-support): aux=do. Main verb "do" is in verbs.lex.
do         VB   aux=do lemma=do
do         VBP  aux=do lemma=do
does       VBZ  aux=do lemma=do morph=do+s
did        VBD  aux=do lemma=do morph=do+ed
# ---------------------------------------------------------------- IN / TO
# pf = preposition form (set automatically to the word itself)
# pt = PP type: loc (location), dir (direction), time, other, of, cmp (comparison)
#      The type of a PP is pt(preposition) ∩ sem(noun):
#      "in the school" -> loc, "in the morning" -> time.
about      IN   pt=other
above      IN   pt=loc
across     IN   pt=loc|dir
after      IN   pt=time
against    IN   pt=other|loc
along      IN   pt=loc|dir
among      IN   pt=loc
around     IN   pt=loc|time
at         IN   pt=loc|time
before     IN   pt=time|loc
behind     IN   pt=loc
below      IN   pt=loc
beneath    IN   pt=loc
beside     IN   pt=loc
between    IN   pt=loc|time
beyond     IN   pt=loc
by         IN   pt=other|loc
despite    IN   pt=other
down       IN   pt=dir|loc
during     IN   pt=time
except     IN   pt=other
for        IN   pt=other|time
from       IN   pt=other|dir
in         IN   pt=loc|time
inside     IN   pt=loc
into       IN   pt=dir
like       IN   pt=other
near       IN   pt=loc
of         IN   pt=of
off        IN   pt=dir|loc
on         IN   pt=loc|time|other
onto       IN   pt=dir
out        IN   pt=dir
outside    IN   pt=loc
over       IN   pt=loc|dir
past       IN   pt=loc|dir
since      IN   pt=time
than       IN   pt=cmp
through    IN   pt=dir|loc
throughout IN   pt=loc|time
till       IN   pt=time
toward     IN   pt=dir
towards    IN   pt=dir
under      IN   pt=loc
until      IN   pt=time
up         IN   pt=dir|loc
upon       IN   pt=loc|other
with       IN   pt=other
within     IN   pt=loc|time
without    IN   pt=other
to         TO   pt=dir
# ---------------------------------------------------------------- CC
and        CC
or         CC
but        CC
nor        CC
# ---------------------------------------------------------------- CD
one        CD   num=sg
two        CD
three      CD
four       CD
five       CD
six        CD
seven      CD
eight      CD
nine       CD
ten        CD
eleven     CD
twelve     CD
twenty     CD
fifty      CD
hundred    CD
thousand   CD
# ---------------------------------------------------------------- RB (closed subclasses)
# rt = adverb type: neg, deg (degree), time, place, freq (frequency), manner, seq
not        RB   rt=neg
n't        RB   rt=neg lemma=not
very       RB   rt=deg
quite      RB   rt=deg
too        RB   rt=deg
so         RB   rt=deg
rather     RB   rt=deg
really     RB   rt=deg
extremely  RB   rt=deg
fairly     RB   rt=deg
pretty     RB   rt=deg
always     RB   rt=freq
often      RB   rt=freq
usually    RB   rt=freq
sometimes  RB   rt=freq
never      RB   rt=freq neg=yes
rarely     RB   rt=freq
seldom     RB   rt=freq
frequently RB   rt=freq
here       RB   rt=place
there      RB   rt=place
everywhere RB   rt=place
somewhere  RB   rt=place
home       RB   rt=place
outside    RB   rt=place
inside     RB   rt=place
anywhere   RB   rt=place
abroad     RB   rt=place
now        RB   rt=time tense=pres|fut|perf
then       RB   rt=time
soon       RB   rt=time tense=pres|fut
later      RB   rt=time tense=past|fut
late       RB   rt=time
# asp: aspectual adverbs, can also stand before the verb ("has already finished")
already    RB   rt=asp tense=past|pres|perf
ever       RB   rt=asp
yet        RB   rt=time tense=pres|perf
before     RB   rt=time tense=past|perf
overnight  RB   rt=time
recently   RB   rt=asp tense=past|pres|perf
lately     RB   rt=time tense=past|pres|perf
early      RB   rt=time
again      RB   rt=time
lastly     RB   rt=seq
first      RB   rt=seq
finally    RB   rt=seq
# ---------------------------------------------------------------- RBR / RBS
more       RBR
less       RBR
most       RBS
least      RBS
# ---------------------------------------------------------------- temporal nouns
# PTB tags these NN and parses them as NP-TMP; tmpn=yes keeps them out of
# ordinary NPs. tense restricts the verb tense they can modify.
yesterday  NN   tmpn=yes sem=time tense=past
today      NN   tmpn=yes sem=time
tonight    NN   tmpn=yes sem=time tense=pres|fut|perf
tomorrow   NN   tmpn=yes sem=time tense=pres|fut
# ---------------------------------------------------------------- JJ (ordinals; PTB tags them JJ)
# tmp=yes: can start a temporal NP ("last week", "next year")
last       JJ   tmp=yes tense=past
next       JJ   tmp=yes tense=pres|fut
first      JJ
second     JJ
third      JJ
fourth     JJ
fifth      JJ
other      JJ
# ---------------------------------------------------------------- misc
there      EX
's         POS
'          POS
please     UH
oh         UH
yes        UH
# ---------------------------------------------------------------- punctuation
.          .    ptype=decl
!          .    ptype=decl
?          .    ptype=q
