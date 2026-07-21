import re
from collections import defaultdict, Counter
import math


class DescriptionAutocomplete:
    def __init__(self):
        self.descriptions = []
        self.index = defaultdict(set)

    def tokenize(self, text):
        return re.findall(r"\w+", text.lower())

    def add_description(self, description):
        doc_id = len(self.descriptions)

        self.descriptions.append(description)

        # Index every word in the description
        for word in self.tokenize(description):
            self.index[word].add(doc_id)


    def search(self, query, limit=300):
        query_words = self.tokenize(query)

        matches = Counter()

        for doc_id, description in enumerate(self.descriptions):
            desc_words = self.tokenize(description)

            score = 0

            for q in query_words:
                for word in desc_words:
                    if word.startswith(q):
                        score += 1

                        # Exact word bonus
                        if word == q:
                            score += 2

            if score:
                matches[doc_id] = score

        results = sorted(
            matches.items(),
            key=lambda x: x[1],
            reverse=True
        )

        return [
            self.descriptions[doc_id]
            for doc_id, score in results[:limit]
        ]

'''
# Example
autocomplete = DescriptionAutocomplete()

descriptions = [
    "FAA airport departure delays and cancellations 2019",
    "Amtrak national on-time performance delay trends",
    "FRA state rail plan District of Columbia 2017",
    "GTFS static transit schedules and trips",
    "BTS transit safety incidents reported 1990 2024"
]

for desc in descriptions:
    autocomplete.add_description(desc)


print(autocomplete.search("airport delay"))
print(autocomplete.search("rail"))
print(autocomplete.search("transit safety"))
'''