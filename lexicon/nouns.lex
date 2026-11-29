# Common nouns -> NN (singular) and NNS (plural).
# Format: lemma [pl=IRREGULAR_PLURAL] [nopl] [count=...] [sem=...]
#   count  count (default) | mass | count|mass   (mass nouns can stand without a determiner)
#   sem    loc|dir (default) | time   PP types the noun can occur in ("in the morning" = time);
#          other, of and cmp are always added
#   nopl   no plural form is generated
# Regular plurals are produced by spelling rules (story -> stories, box -> boxes).

# --- people
friend
mother
father
brother
sister
parent
child          pl=children
man            pl=men
woman          pl=women
person         pl=people
boy
girl
baby
family
grandfather
grandmother
singer
teacher
student
doctor
neighbor
neighbour
author
writer
king
queen
soldier
farmer
driver
player
worker
team
guest
# --- places
school         count=count|mass   # "go to school"
village
city           pl=cities
town
country
house
home           count=count|mass   # "at home"
room
kitchen
garden
park
street
road
market
shop
office
library
hospital       count=count|mass   # "go to hospital"
museum
church         count=count|mass   # "go to church"
mosque         count=count|mass   # "go to mosque"
river
sea
lake
mountain
forest
beach
world
island
station
airport
university     count=count|mass   # "go to university"
classroom
building
bridge
hotel
restaurant
cinema
field
wall
# --- things
present
gift
book
novel
epic
story
letter
newspaper
magazine
poem
song
film
movie
picture
photo
car
bus
train
bicycle
table
chair
door
window
bed            count=count|mass   # "go to bed"
computer
phone
key
hand
bag
box
ball
pen
pencil
paper          count=count|mass
glass          count=count|mass
tree
flower
fruit          count=count|mass
apple
orange
watermelon     count=count|mass
cake
sandwich
toy
event          sem=time|loc|dir
painting
name
dish
camera
light          count=count|mass
competition    sem=time|loc|dir
language       count=count|mass
game
question
answer
problem
idea
joke
meeting        sem=time|loc|dir
party          sem=time|loc|dir
concert        sem=time|loc|dir
festival       sem=time|loc|dir
lesson         sem=time|loc|dir
exam           sem=time|loc|dir
homework       count=mass nopl
job
dog
cat
bird
horse
fish           pl=fish
animal
star
moon
sun
sky
# --- mass / abstract nouns
dinner         count=count|mass sem=time|loc|dir   # "after dinner"
breakfast      count=count|mass sem=time|loc|dir
lunch          count=count|mass sem=time|loc|dir
food           count=count|mass
water          count=mass
milk           count=mass nopl
tea            count=count|mass
coffee         count=count|mass
bread          count=mass nopl
music          count=mass nopl
moonlight      count=mass nopl
sunlight       count=mass nopl
history        count=count|mass
culture        count=count|mass
art            count=count|mass
science        count=count|mass
nature         count=mass nopl
literature     count=mass nopl
information    count=mass nopl
advice         count=mass nopl
money          count=mass nopl
love           count=mass nopl
peace          count=mass nopl
work           count=count|mass
news           count=mass nopl
weather        count=mass nopl
rain           count=mass
snow           count=mass nopl
football       count=mass nopl
english        count=mass nopl
mathematics    count=mass nopl
# --- time nouns (meals and events above are also sem=time: "after dinner")
morning        sem=time
evening        sem=time
afternoon      sem=time
night          sem=time
day            sem=time
week           sem=time
weekend        sem=time
month          sem=time
year           sem=time
hour           sem=time
minute         sem=time
moment         sem=time
midnight       sem=time count=count|mass
summer         sem=time count=count|mass
winter         sem=time count=count|mass
spring         sem=time count=count|mass
autumn         sem=time count=count|mass
holiday        sem=time
time           sem=time count=count|mass
