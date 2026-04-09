# Magic: the Gathering Reprint Analyzer

This program reads data on the printings of Magic: the Gathering cards, then prints data about their reprint history.

## Instructions for Build and Use

[Software Demo](https://youtu.be/LaRDe5FXcvg)

Steps to build and/or run the software:

1. Have a working install of python (You can check this using the terminal command `python --version`)
2. Connect to the internet, the card data is not stored locally
3. Open a terminal window, and navigate to the folder you downloaded this repository to.
4. run the command `python reprints.py`

Instructions for using the software:

1. When the program starts, it will begin retrieving the card and set data. Be patient, there are tens of thousands of card printings to go through. The program will report on tasks completed along the way.
2. The first table printed will contain the ten cards with the most reprints, along with how many printings of that card exist.
3. The second table contains the ten cards that got their first reprints after the longest time, along with the set codes for their initial printing and first reprint, the release dates of those sets, and the time span between the two.
4. The third table reports the ten sets that reprinted the most cards that had not been previously reprinted, with both name and set code, and how many such reprints they contained.

## Development Environment

To recreate the development environment, you need the following software and/or libraries with the specified versions:

* Python
* Pandas
* Requests
* Datetime

## Useful Websites to Learn More

I found these websites useful in developing this software:

* Magic: The Gathering Developers Discord 
* [MTGJSON Documentation](https://mtgjson.com/)
* [Python4DS](https://aeturrell.github.io/python4DS/welcome.html)

## Future Work

The following items I plan to fix, improve, and/or add to this project in the future:

* [ ] Cleaner data presentation, removing row indexes
* [ ] Refine card disambiguation, so double-sided versions of cards (Sol Ring // Sol Ring), for example, combine with the single-sided version.
* [ ] Refine set parsing to properly account for codes that represent products released at different times (Secret Lair, Event Promos, The List, etc.)