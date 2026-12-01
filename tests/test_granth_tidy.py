"""granth.tidy: model output is re-attributed to the verse it matches, and unsupported text is dropped."""
from ayuverse import granth

HITS = [{"gist": "Warm water is drunk after ghee; soup after oil; rice-water after animal fat or marrow."},
        {"gist": "Oleation is not advised for those who need drying therapy and for those with greatly increased kapha and fat."}]

def test_reassigns_wrong_marker():
    out = granth.tidy("[1] Oleation is not advised for those with greatly increased kapha and fat.", HITS)
    assert out.endswith("[2].")

def test_drops_unsupported_and_fragments():
    out = granth.tidy("1. Warm water is drunk after ghee. [1]\n2. Ghee cures every disease of the body quickly.\nSigns: [1]", HITS)
    assert out == "Warm water is drunk after ghee [1]."

def test_rejects_echoed_prompt():
    assert granth.tidy("Sources:\n[1] ... (meaning: warm water)", HITS) is None

def test_drops_near_duplicates():
    out = granth.tidy("Warm water is drunk after ghee [1]. Warm water is drunk after the ghee [1].", HITS)
    assert out.count("[1]") == 1

def test_fixes_copied_typos_and_drops_cut_off_tail():
    out = granth.tidy("Warm water is drunk after ghee; soup after oil [1]. Rice-watre is drunk after animal fat or marow", HITS)
    assert out == "Warm water is drunk after ghee; soup after oil [1]."
    assert granth.tidy("Rice-watre is drunk after animal fat or marrow [1].", HITS) == "Rice-water is drunk after animal fat or marrow [1]."
