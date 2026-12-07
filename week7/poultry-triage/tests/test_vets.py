import vets


def write(tmp_path, text):
    f = tmp_path / "vets.csv"
    f.write_text(text, encoding="utf-8")
    return f


def test_missing_file_means_no_vets(tmp_path):
    assert vets.load_vets(tmp_path / "nope.csv") == []


def test_header_only_file_means_no_vets(tmp_path):
    assert vets.load_vets(write(tmp_path, "name,area,phone\n")) == []


def test_the_real_file_starts_empty():
    assert vets.load_vets() == []


def test_good_rows_are_read(tmp_path):
    f = write(tmp_path, "name,area,phone\nDr Example,Nakuru,+254 700 000 000\nAgrovet One,Thika,0711 000 000\n")
    found = vets.load_vets(f)
    assert [v["name"] for v in found] == ["Dr Example", "Agrovet One"]
    assert found[0]["phone"] == "+254 700 000 000"


def test_rows_with_a_missing_name_or_a_bad_phone_are_skipped(tmp_path):
    f = write(tmp_path, "name,area,phone\n,Nakuru,0700 000 000\nDr X,Nakuru,call me\nDr Y,Nakuru,=cmd|calc\nDr Z,Kisii,0722 000 000\n")
    assert [v["name"] for v in vets.load_vets(f)] == ["Dr Z"]


def test_the_list_is_capped(tmp_path):
    rows = "".join(f"Vet {i},Town,0700 000 {i:03d}\n" for i in range(40))
    assert len(vets.load_vets(write(tmp_path, "name,area,phone\n" + rows))) == vets.MAX_VETS


def test_a_file_saved_by_excel_with_a_marker_at_the_start_still_works(tmp_path):
    f = tmp_path / "vets.csv"
    f.write_bytes("﻿name,area,phone\nDr Q,Embu,0733 000 000\n".encode("utf-8"))
    assert vets.load_vets(f)[0]["name"] == "Dr Q"