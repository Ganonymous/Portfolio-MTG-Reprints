import pandas as pd
import requests
import datetime as dt

#Get the data from the URLs and return the "data" field of the JSON response
def load_json(url):
    response = requests.get(url)
    response.raise_for_status()  # Check if the request was successful
    json_data = response.json()
    return json_data["data"]

#Get rid of fields not related to when cards were printed.
def trim_card(card):
    return {
        "name": card[0]["name"],
        "firstPrinting": card[0]["firstPrinting"] if "firstPrinting" in card[0] else None,
        "printings": card[0]["printings"] if "printings" in card[0] else None
    }

#Make the card data dataframe-ready.
def df_data (card, sets_df):
    return_obj = {
        "name": card["name"],
        "first_print_set": "",
        "first_print_date": None,
        "num_printings": 0,
        "first_reprint_set": "",
        "first_reprint_date": None
    }
    if (card["printings"] is not None and len(card["printings"]) > 0):
        return_obj["num_printings"] = len(card["printings"])
        printings_dates = []
        for printing in card["printings"]:
            set_info = sets_df[sets_df["code"] == printing]
            if not set_info.empty:
                release_date = set_info.iloc[0]["releaseDate"]
                printings_dates.append({"set": printing, "releaseDate": release_date})
        printings_dates.sort(key=lambda x: x["releaseDate"])

        bad_date_promos = ["PMEI", "PAST", "SPG", "SLX", "SLP", "SLD", "PLST"]
        for printing in printings_dates:
            if printing["set"] in bad_date_promos:
                printings_dates.remove(printing)
        if(len(printings_dates) == 0):
            return return_obj
        return_obj["first_print_set"] = printings_dates[0]["set"]
        return_obj["first_print_date"] = printings_dates[0]["releaseDate"]
        if len(printings_dates) > 1:
            return_obj["first_reprint_set"] = printings_dates[1]["set"]
            return_obj["first_reprint_date"] = printings_dates[1]["releaseDate"]
    elif (card["firstPrinting"] is not None):
        num_printings = 1
        set_info = sets_df[sets_df["code"] == card["firstPrinting"]]
        if not set_info.empty:
            return_obj["first_print_set"] = card["firstPrinting"]
            return_obj["first_print_date"] = set_info.iloc[0]["releaseDate"]
    return return_obj

def readable_timedelta(td):
    if td is None:
        return None
    days = td.days if isinstance(td, dt.timedelta) else td
    years = days // 365
    months = (days % 365) // 30
    remaining_days = (days % 365) % 30
    result = []
    if years > 0:
        result.append(f"{years} year{'s' if years > 1 else ''}")
    if months > 0:
        result.append(f"{months} month{'s' if months > 1 else ''}")
    if remaining_days > 0:
        result.append(f"{remaining_days} day{'s' if remaining_days > 1 else ''}")
    return ", ".join(result)

def findSetName(set_code, sets_df):
    set_info = sets_df[sets_df["code"] == set_code]
    if not set_info.empty:
        return set_info.iloc[0]["name"]
    return None

setsUrl = "https://mtgjson.com/api/v5/SetList.json"
atomicCardsUrl = "https://mtgjson.com/api/v5/AtomicCards.json"

print("Loading data from URLs...")
print("Getting sets")
sets = load_json(setsUrl)
print("Sets retrieved.")
print("Getting the cards. This may take a while")
atomicCards = load_json(atomicCardsUrl)
print("Cards retrieved. Starting data processing...")

sets_df = pd.DataFrame(sets)
sets_df = sets_df[["code", "name", "releaseDate"]]
sets_df["releaseDate"] = sets_df["releaseDate"].apply(lambda x: dt.date.fromisoformat(str(x)))


trimmed_cards = [trim_card(atomicCards[card]) for card in atomicCards]
cards_df = pd.DataFrame([df_data(card, sets_df) for card in trimmed_cards])

basic_lands = ["Plains", "Island", "Swamp", "Mountain", "Forest", "Plains // Plains", "Island // Island", "Swamp // Swamp", "Mountain // Mountain", "Forest // Forest"]
cards_df = cards_df.query("~name.isin(@basic_lands) and num_printings > 1")
cards_df = cards_df.dropna(subset=["first_print_date", "first_reprint_date"])
cards_df = cards_df.sort_values(by="num_printings", ascending=False)
print("The most reprinted cards (excluding basic lands) are:")
print(cards_df[["name", "num_printings"]].head(10))

cards_df["days_to_reprint"] = (cards_df["first_reprint_date"] - cards_df["first_print_date"])
cards_df = cards_df.sort_values(by="days_to_reprint", ascending=False)
cards_df["time_to_reprint"] = cards_df["days_to_reprint"].apply(lambda x: readable_timedelta(x))
print("The cards that took the longest time to be reprinted (but have been reprinted at least once) are:")
print(cards_df[["name", "first_print_set", "first_print_date", "first_reprint_set", "first_reprint_date", "time_to_reprint"]].head(10))

reprint_sets = cards_df.groupby("first_reprint_set")[["name"]].count().reset_index().rename(columns={"name": "num_first_reprints", "first_reprint_set": "set_code"})
reprint_sets["set_name"] = reprint_sets["set_code"].apply(lambda x: findSetName(x, sets_df))
reprint_sets = reprint_sets.sort_values(by="num_first_reprints", ascending=False)
print("The sets that were the first reprint for the most cards are:")
print(reprint_sets[["set_code", "set_name", "num_first_reprints"]].head(10))