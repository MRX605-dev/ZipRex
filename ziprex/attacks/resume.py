from ..core.state import load_state
from ..ui.colors import info, error
from .wordlist import wordlist_attack, common_then_deeper, hybrid_wordlist
from .brute import digit_bruteforce, letter_bruteforce, letter_digit_combo
from .pattern import pattern_attack
from .dates import date_attack
from .name_year import name_year_combo

def resume_attack(engine):
	state = load_state()
	if not state:
		error("No saved state found.")
		return None
	info(f"Resuming from state: mode={state.get('mode')} tried={state.get('tried')}")
	mode = state.get("mode")
	extra = state.get("extra", {})
	last = state.get("last_pwd")
	if mode == "wordlist":
		return wordlist_attack(engine, extra.get("path"), resume_from=last)
	elif mode == "digits":
		return digit_bruteforce(engine, extra.get("length"), extra.get("order", "random"), resume_from=last)
	elif mode == "letters":
		return letter_bruteforce(engine, extra.get("length"), extra.get("case", "both"), extra.get("order", "random"), resume_from=last)
	elif mode == "dates":
		return date_attack(engine, extra.get("ys"), extra.get("ye"), resume_from=last)
	elif mode == "pattern":
		return pattern_attack(engine, extra.get("pattern"), resume_from=last)
	elif mode == "let_dig":
		return letter_digit_combo(engine, extra.get("style"), extra.get("ll"), extra.get("ld"), extra.get("case", "lower"), extra.get("order", "random"), resume_from=last)
	elif mode == "name_year":
		return name_year_combo(engine, extra.get("name"), extra.get("ys"), extra.get("ye"), resume_from=last)
	elif mode == "hybrid":
		return hybrid_wordlist(engine, extra.get("path"), extra.get("digits", 2),
							   extra.get("symbols", False), resume_from=last)
	elif mode == "common":
		return common_then_deeper(engine)
	else:
		error(f"Unknown mode in state: {mode}")
		return None
