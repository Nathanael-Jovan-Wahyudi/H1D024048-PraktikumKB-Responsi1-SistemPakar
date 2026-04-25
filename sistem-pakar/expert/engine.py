from expert.knowledge_base import FORWARD_RULES, PROFILES


def _rule_match(conditions, answers):
    """Rule cocok jika semua kondisi rule sudah diketahui dan bernilai sesuai."""
    for question_id, expected in conditions.items():
        if question_id not in answers:
            return False
        if answers[question_id] is not expected:
            return False
    return True


def _heuristic_profile(answers):
    """Fallback saat tidak ada rule yang cocok penuh."""
    if answers.get("Q1") is False:
        if answers.get("Q6") is True and answers.get("Q7") is True:
            return "meta_chaser"
        if answers.get("Q5") is True and answers.get("Q6") is False:
            return "waifu_collector"
        return "true_f2p"

    if answers.get("Q9") is True and answers.get("Q8") is True:
        return "gacha_addict"
    if answers.get("Q3") is True and answers.get("Q2") is True and answers.get("Q10") is True and answers.get("Q4") is False:
        return "whale_terkontrol"
    if answers.get("Q8") is True:
        return "impulsive_spender"
    if answers.get("Q5") is True and answers.get("Q6") is False:
        return "waifu_collector"
    if answers.get("Q6") is True and answers.get("Q7") is True:
        return "meta_chaser"
    if answers.get("Q2") is True and answers.get("Q4") is False and answers.get("Q3") is False:
        return "smart_dolphin"
    return "smart_dolphin"


def evaluate_rules(answers):
    """Menjalankan forward chaining dan mengembalikan profil hasil."""
    for rule in FORWARD_RULES:
        if _rule_match(rule["conditions"], answers):
            profile_key = rule["profile"]
            return profile_key, rule["id"]

    profile_key = _heuristic_profile(answers)
    return profile_key, "heuristic"


def build_result_payload(profile_key, answers):
    """Membentuk format JSON hasil akhir sesuai spesifikasi."""
    profile = PROFILES[profile_key]
    jawaban_log = {qid: ("Ya" if value else "Tidak") for qid, value in sorted(answers.items())}

    return {
        "selesai": True,
        "profil": profile["profil"],
        "emoji": profile["emoji"],
        "risiko": profile["risiko"],
        "warna_risiko": profile["warna_risiko"],
        "deskripsi": profile["deskripsi"],
        "powercreep_dampak": profile["powercreep_dampak"],
        "rekomendasi": profile["rekomendasi"],
        "jawaban_log": jawaban_log,
    }
