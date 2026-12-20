import re
from functools import cache

from .predict import load_model
from .preprocess import clean


@cache
def vocabulary():
    return load_model()[0].get_feature_names_out()


def explain(text):
    text = clean(text)
    model = load_model()
    vectorizer, classifier = model[0], model[-1]
    features = vectorizer.transform([text])
    sign = 1 if classifier.classes_[1] == "fake" else -1
    weights = features.data * classifier.coef_[0, features.indices] * sign
    strongest = sorted(zip(features.indices, weights), key=lambda pair: -abs(pair[1]))[:6]
    tokens = list(re.finditer(vectorizer.token_pattern, text))
    terms, matches = [], {}
    for index, weight in strongest:
        if not weight:
            continue
        term = str(vocabulary()[index])
        direction = "fake" if weight > 0 else "real"
        terms.append(dict(term=term, direction=direction, weight=float(weight)))
        words = term.split()
        for i in range(len(tokens) - len(words) + 1):
            group = tokens[i:i + len(words)]
            if [m.group().lower() for m in group] == words:
                start, end = group[0].start(), group[-1].end()
                if all(j not in matches for j in range(i, i + len(words))):
                    for j in range(i, i + len(words)):
                        matches[j] = (start, end, direction)
    spans, cursor = [], 0
    for start, end, direction in sorted(set(matches.values())):
        spans.extend([(text[cursor:start], None), (text[start:end], direction)])
        cursor = end
    spans.append((text[cursor:], None))
    return dict(terms=terms, spans=spans)
