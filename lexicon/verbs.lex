# Main verbs -> VB, VBP, VBZ, VBD, VBN, VBG.
# Format: lemma [3sg=..] [past=..] [ppart=..] [ing=..] [dbl] feature=value ...
#   dbl     double the final consonant (stop -> stopped, stopping)
#   subcat  complement frames (set):
#             intr   no complement             "I came"
#             np     one object                "I enjoy novels"
#             np_np  two objects               "I bought my friend a present"
#             pp     PP complement             "Epics tell about history"
#             np_pp  object + PP complement    "I put the book on the table", "help me with X"
#             pp_pp  source + goal PPs         "I flew from Istanbul to London"
#             vpto   to-infinitive             "I want to go home"
#             adjp   adjective complement      "The weather has become cold"
#             np_adjp object + adjective     "Keep the room clean"
#             np_vp  object + bare infinitive  "Let us visit the museum"
#   pcomp   prepositions the PP complement may start with ("listen to", "go to")
#   mot     yes for directional motion verbs (go, come, ...): location PPs ("in the school")
#           cannot modify them, only direction PPs can be their complements ("go to school")
# The auxiliaries be/have/do are in closed_class.lex; here "have" and "do" are main verbs.

# --- verbs used in the example sentences
buy        past=bought                 subcat=np|np_np
enjoy                                  subcat=np
help                                   subcat=np|intr|np_pp pcomp=with
tell       past=told                   subcat=np|np_np|pp|np_pp pcomp=about|to
attend                                 subcat=np|intr
watch                                  subcat=np|intr
come       past=came ppart=come        subcat=intr|pp|pp_pp pcomp=to|into|from|toward|towards mot=yes
listen                                 subcat=intr|pp pcomp=to
read       past=read                   subcat=np|intr
go         past=went ppart=gone        subcat=intr|pp|pp_pp pcomp=to|into|toward|towards mot=yes
# --- movement verbs (only the directional ones are mot=yes: "I walked in the park" is fine)
walk                                   subcat=intr|pp|pp_pp pcomp=to|into|toward|towards
run        past=ran ppart=run dbl      subcat=intr|pp|pp_pp pcomp=to|into|toward|towards
travel                                 subcat=intr|pp|pp_pp pcomp=to
drive      past=drove ppart=driven     subcat=intr|np|pp|pp_pp pcomp=to
fly        past=flew ppart=flown       subcat=intr|pp|pp_pp pcomp=to
arrive                                 subcat=intr|pp pcomp=at|in
return                                 subcat=intr|pp|np|pp_pp pcomp=to|from mot=yes
move                                   subcat=intr|pp|pp_pp pcomp=to|into mot=yes
leave      past=left                   subcat=intr|np mot=yes
# --- transitive verbs
see        past=saw ppart=seen         subcat=np|intr
like                                   subcat=np|vpto
love                                   subcat=np|vpto
hate                                   subcat=np|vpto
want                                   subcat=np|vpto
need                                   subcat=np|vpto
eat        past=ate ppart=eaten        subcat=np|intr
drink      past=drank ppart=drunk      subcat=np|intr
cook                                   subcat=np|intr|np_np
make       past=made                   subcat=np|np_np
take       past=took ppart=taken       subcat=np|np_pp pcomp=to
bring      past=brought                subcat=np|np_np|np_pp pcomp=to
find       past=found                  subcat=np
lose       past=lost                   subcat=np
open                                   subcat=np|intr
close                                  subcat=np|intr
visit                                  subcat=np
meet       past=met                    subcat=np|intr
know       past=knew ppart=known       subcat=np|intr
learn                                  subcat=np|intr|vpto
study                                  subcat=np|intr
teach      past=taught                 subcat=np|np_np|intr
write      past=wrote ppart=written    subcat=np|np_np|intr
draw       past=drew ppart=drawn       subcat=np|intr
sing       past=sang ppart=sung        subcat=np|intr
play                                   subcat=np|intr
win        past=won dbl                subcat=np|intr
build      past=built                  subcat=np
clean                                  subcat=np|intr
wash                                   subcat=np|intr
carry                                  subcat=np|np_pp pcomp=to|into|onto
call                                   subcat=np
answer                                 subcat=np|intr
ask                                    subcat=np|np_np|intr
finish                                 subcat=np|intr
start                                  subcat=np|intr|vpto
begin      past=began ppart=begun dbl  subcat=np|intr|vpto
plant                                  subcat=np
catch      past=caught                 subcat=np
paint                                  subcat=np|intr
forget     past=forgot ppart=forgotten dbl subcat=np|intr|vpto
remember                               subcat=np|intr|vpto
understand past=understood             subcat=np|intr
celebrate                              subcat=np
prepare                                subcat=np|intr
admire                                 subcat=np
describe                               subcat=np
explain                                subcat=np|np_pp pcomp=to
protect                                subcat=np
have       past=had 3sg=has            subcat=np
do         past=did ppart=done 3sg=does subcat=np
# --- verbs with infinitival complements
try                                    subcat=np|intr|vpto
decide                                 subcat=intr|vpto
plan       dbl                         subcat=np|vpto
hope                                   subcat=intr|vpto
# --- linking verbs and object + bare infinitive
become     past=became ppart=become    subcat=adjp|np
let        past=let dbl                subcat=np_vp
get        past=got ppart=gotten dbl   subcat=adjp|np
keep       past=kept                   subcat=np|np_adjp
smell                                  subcat=adjp|intr|np
# --- more transitive verbs
choose     past=chose ppart=chosen     subcat=np|intr
invite                                 subcat=np|np_pp pcomp=to
display                                subcat=np
publish                                subcat=np
serve                                  subcat=np|np_np|intr
ring       past=rang ppart=rung        subcat=intr|np
feed       past=fed                    subcat=np|np_np
damage                                 subcat=np
discuss                                subcat=np
reach                                  subcat=np
approach                               subcat=np|intr
say        past=said                   subcat=np|np_pp pcomp=to
suggest                                subcat=np|np_pp pcomp=to
# --- ditransitive / object + PP
give       past=gave ppart=given       subcat=np_np|np_pp|np pcomp=to
send       past=sent                   subcat=np_np|np_pp|np pcomp=to
show                                   subcat=np_np|np_pp|np pcomp=to
sell       past=sold                   subcat=np_np|np_pp|np pcomp=to
put        past=put dbl                subcat=np_pp pcomp=on|in|into|under
# --- verbs with PP complements
look                                   subcat=intr|pp|adjp pcomp=at|for
wait                                   subcat=intr|pp pcomp=for
talk                                   subcat=intr|pp pcomp=about|to|with
think      past=thought                subcat=intr|pp pcomp=about|of
speak      past=spoke ppart=spoken     subcat=intr|pp|np pcomp=about|to|with
belong                                 subcat=pp pcomp=to
depend                                 subcat=pp pcomp=on
agree                                  subcat=intr|pp pcomp=with
# --- intransitive verbs
sleep      past=slept                  subcat=intr
live                                   subcat=intr
work                                   subcat=intr
smile                                  subcat=intr
laugh                                  subcat=intr
cry                                    subcat=intr
sit        past=sat dbl                subcat=intr
stand      past=stood                  subcat=intr
stay                                   subcat=intr
swim       past=swam ppart=swum dbl    subcat=intr
rain                                   subcat=intr
happen                                 subcat=intr
fall       past=fell ppart=fallen      subcat=intr
die                                    subcat=intr
grow       past=grew ppart=grown       subcat=intr|np
shine      past=shone                  subcat=intr
