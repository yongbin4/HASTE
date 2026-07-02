"""
Competition Tagger: maps competitions to domains.

Manual dict for known competitions, LLM-free heuristic fallback
based on C1's TaskProfile for unknown ones.
"""

from collections import defaultdict
from typing import Optional

from haste.understanding.schemas import C1Output

# Manual domain map for known MLE-Bench competitions
DOMAIN_MAP = {
    # Tabular
    "spaceship-titanic": "tabular",
    "playground-series-s3e18": "tabular",
    "tabular-playground-series-dec-2021": "tabular",
    "tabular-playground-series-may-2022": "tabular",
    "nomad2018-predict-transparent-conductors": "tabular",
    "random-acts-of-pizza": "tabular",
    "new-york-city-taxi-fare-prediction": "tabular",
    "ventilator-pressure-prediction": "tabular",
    "osic-pulmonary-fibrosis-progression": "tabular",
    "predict-volcanic-eruptions-ingv-oe": "tabular",
    "petfinder-pawpularity-score": "tabular",
    "learning-agency-lab-automated-essay-scoring-2": "tabular",
    "google-quest-challenge": "tabular",
    "leaf-classification": "tabular",
    "champs-scalar-coupling": "tabular",
    "stanford-covid-vaccine": "tabular",
    "smartphone-decimeter-2022": "tabular",
    "ml2021spring-hw2": "tabular",
    "mlsp-2013-birds": "tabular",
    "h-and-m-personalized-fashion-recommendations": "tabular",
    "nfl-player-contact-detection": "tabular",
    "icecube-neutrinos-in-deep-ice": "tabular",
    # Vision
    "digit-recognizer": "vision",
    "invasive-species-monitoring": "vision",
    "paddy-disease-classification": "vision",
    "plant-seedlings-classification": "vision",
    "aerial-cactus-identification": "vision",
    "dog-breed-identification": "vision",
    "dogs-vs-cats-redux-kernels-edition": "vision",
    "cassava-leaf-disease-classification": "vision",
    "histopathologic-cancer-detection": "vision",
    "plant-pathology-2020-fgvc7": "vision",
    "plant-pathology-2021-fgvc8": "vision",
    "siim-isic-melanoma-classification": "vision",
    "denoising-dirty-documents": "vision",
    "herbarium-2020-fgvc7": "vision",
    "herbarium-2021-fgvc8": "vision",
    "herbarium-2022-fgvc9": "vision",
    "hotel-id-2021-fgvc8": "vision",
    "imet-2020-fgvc7": "vision",
    "inaturalist-2019-fgvc6": "vision",
    "iwildcam-2019-fgvc6": "vision",
    "iwildcam-2020-fgvc7": "vision",
    "kuzushiji-recognition": "vision",
    "whale-categorization-playground": "vision",
    "the-icml-2013-whale-challenge-right-whale-redux": "vision",
    "statoil-iceberg-classifier-challenge": "vision",
    "tgs-salt-identification-challenge": "vision",
    "hubmap-kidney-segmentation": "vision",
    "ranzcr-clip-catheter-line-classification": "vision",
    "rsna-2022-cervical-spine-fracture-detection": "vision",
    "rsna-breast-cancer-detection": "vision",
    "rsna-miccai-brain-tumor-radiogenomic-classification": "vision",
    "uw-madison-gi-tract-image-segmentation": "vision",
    "vinbigdata-chest-xray-abnormalities-detection": "vision",
    "siim-covid19-detection": "vision",
    "google-research-identify-contrails-reduce-global-warming": "vision",
    "vesuvius-challenge-ink-detection": "vision",
    "seti-breakthrough-listen": "vision",
    "hms-harmful-brain-activity-classification": "vision",
    "aptos2019-blindness-detection": "vision",
    "3d-object-detection-for-autonomous-vehicles": "vision",
    "multi-modal-gesture-recognition": "vision",
    "cdiscount-image-classification-challenge": "vision",
    # NLP
    "detecting-insults-in-social-commentary": "nlp",
    "movie-review-sentiment-analysis-kernels-only": "nlp",
    "spooky-author-identification": "nlp",
    "jigsaw-toxic-comment-classification-challenge": "nlp",
    "jigsaw-unintended-bias-in-toxicity-classification": "nlp",
    "tweet-sentiment-extraction": "nlp",
    "us-patent-phrase-to-phrase-matching": "nlp",
    "lmsys-chatbot-arena": "nlp",
    "AI4Code": "nlp",
    "billion-word-imputation": "nlp",
    "bms-molecular-translation": "nlp",
    "chaii-hindi-and-tamil-question-answering": "nlp",
    "facebook-recruiting-iii-keyword-extraction": "nlp",
    "text-normalization-challenge-english-language": "nlp",
    "text-normalization-challenge-russian-language": "nlp",
    "tensorflow2-question-answering": "nlp",
    # Audio
    "freesound-audio-tagging-2019": "tabular",  # treat as tabular (feature-based)
    "tensorflow-speech-recognition-challenge": "vision",  # spectrogram-based
    "alaska2-image-steganalysis": "vision",
}


def tag_competition(competition_id: str, c1_output: Optional[C1Output] = None) -> str:
    """
    Return domain tag for a competition.

    Uses manual map first, then infers from C1 TaskProfile if available.
    Defaults to 'tabular' if unknown.
    """
    if competition_id in DOMAIN_MAP:
        return DOMAIN_MAP[competition_id]

    if c1_output:
        return _infer_domain(c1_output)

    return "tabular"


def group_by_domain(competition_ids: list[str]) -> dict[str, list[str]]:
    """Group competition IDs by domain tag."""
    groups = defaultdict(list)
    for comp_id in competition_ids:
        domain = tag_competition(comp_id)
        groups[domain].append(comp_id)
    return dict(groups)


def _infer_domain(c1_output: C1Output) -> str:
    """Infer domain from C1 TaskProfile characteristics."""
    profile = c1_output.task_profile

    # Check for text features
    if profile.text_features is not None and profile.text_features > 0:
        return "nlp"

    # Check for high categorical ratio (often NLP-like)
    if (profile.categorical is not None and profile.categorical > 0
            and profile.numerical is not None and profile.numerical == 0):
        return "nlp"

    # Check for image indicators in feature count
    # (image datasets often have very high feature counts or very low tabular features)
    if (profile.features is not None and profile.features <= 2
            and profile.rows is not None and profile.rows > 1000):
        return "vision"

    return "tabular"
