# Wardrobe

A catalogue of the clothes in one household: what each piece is, whose it is, and where it is right now.

## Language

### Clothes

**Item name**:
What an Item is called. Either typed by hand or, when left empty, built from its Main colour, Pattern and Subtype
(or Type), as in "Navy striped Shirt".
_Avoid_: Title, label

**Item**:
One physical piece of clothing that can be picked up and moved on its own. A pair of shoes is one Item; three
identical T-shirts are three Items.
_Avoid_: Garment, clothing, piece, article

**Type**:
The broad category an Item belongs to, such as shirt, trousers, shoes or belt. Every Item has exactly one.
_Avoid_: Category, kind

**Subtype**:
A narrower category within exactly one Type, such as jeans (trousers) or boots (shoes). An Item may have none.
_Avoid_: Style, variant

**Owner**:
The household member an Item belongs to, as one of the people set up in Home Assistant. Optional.
_Avoid_: User, wearer

**Main colour**:
The single colour that best describes an Item, chosen from a fixed palette.
_Avoid_: Primary colour, base colour

**Accent colour**:
Any further colour on an Item, from the same palette. An Item may have none or several.
_Avoid_: Secondary colour, trim

**Pattern**:
The surface design of an Item: plain, striped, checked, floral and so on. Optional.
_Avoid_: Print, design

**Fit**:
How an Item is cut to sit on the body: skinny, slim, regular, relaxed, oversized and so on. Optional.
_Avoid_: Cut, style

**Material**:
What an Item is mainly made of: cotton, wool, denim, leather and so on. One per Item, the main one for a blend.
Optional.
_Avoid_: Fabric, composition

**Brand**:
Who made an Item. The list starts empty and grows as Items are added. Optional.
_Avoid_: Label, maker, designer

**Size**:
The size as written on the label, in whatever system that label uses. Optional.

**Photo**:
The one picture that shows what an Item looks like.
_Avoid_: Image, picture, thumbnail

**Retired**:
An Item that has left the household (donated, sold, thrown out) but is kept on record. A Retired Item has no
Location.
_Avoid_: Deleted, archived, removed

**Merge**:
Replacing one Type, Subtype, Pattern, Fit, Material or Brand with another on every Item that uses it, then removing the first. The
way to get rid of an entry that Items still use.
_Avoid_: Combine, replace

### Places

**Location**:
Anywhere an Item can be at a given moment. Every Item that is not Retired is in exactly one Location. Locations do
not contain other Locations, no two share a name, and a Location that still holds Items cannot be deleted.
_Avoid_: Storage, place, container

**Location kind**:
What sort of place a Location is, from a fixed list: wardrobe, drawer, shelf, laundry, away, other.
_Avoid_: Location type

**Wardrobe**:
A Location of kind wardrobe: a piece of furniture where Items are kept.
_Avoid_: Closet, cupboard

**Laundry**:
A Location of kind laundry, for Items waiting to be washed.
_Avoid_: Wash, hamper, basket

**Away**:
A Location of kind away, for Items that are out of the house for now: packed in a suitcase, lent out, at the
cleaner's.
_Avoid_: Out, elsewhere

**Move**:
Changing which Location an Item is in. Each Item remembers when it was last Moved.
_Avoid_: Transfer, relocate

### Planned

**Outfit**:
A named set of Items meant to be worn together.
_Avoid_: Look, combination, set
