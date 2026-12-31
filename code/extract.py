"""Offline extraction only. Run with Python -B, a raw input directory and a fresh destination."""
import bz2
import csv
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
import re
import subprocess
import sys
from zipfile import ZipFile

import numpy as np
import yaml


def pdf(stem):
    return subprocess.check_output(
        ["pdftotext", "-layout", str(raw / (stem + ".pdf")), "-"], text=True
    )


def emit(name, header, rows, expected):
    assert len(rows) == expected
    with (dest / (name + ".tsv")).open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(header.split())
        for row in rows:
            assert len(row) == len(header.split())
            writer.writerow(row)


def dayabay():
    meta = json.loads((raw / "db.json").read_text())
    record = json.loads((raw / "doi.json").read_text())["data"]["attributes"]
    whl, = [f for f in meta["urls"] if f["filename"].endswith(".whl")]
    assert meta["info"]["version"] == "1.0.1"
    assert sha256((raw / "db.whl").read_bytes()).hexdigest() == whl["digests"]["sha256"]
    assert meta["info"]["project_urls"]["Data"].endswith(record["doi"])
    assert "arXiv:2211.14988" in [s["relatedIdentifier"] for s in record["relatedIdentifiers"]]
    z = ZipFile(raw / "db.whl")
    assert z.testzip() is None
    root = "dayabay_data_official/data/"
    assert yaml.safe_load(z.read(root+"tsv/dataset_info.yaml"))["version"] == record["version"] == "1.0.0"

    def array(name):
        return np.load(BytesIO(z.read(root+"npz/"+name+".npz")), allow_pickle=False)

    def param(name):
        return yaml.safe_load(z.read(root+"tsv/parameters/"+name+".yaml"))

    def parameters(name):
        return param(name)["parameters"]

    def table(name):
        content = bz2.decompress(z.read(root+"tsv/"+name+".tsv.bz2")).decode()
        return list(csv.DictReader(StringIO(content), delimiter="\t"))

    base = "dayabay_dataset/dayabay_"
    ads = ["AD11","AD12","AD21","AD22","AD31","AD32","AD33","AD34"]
    active = {6: ads[:3]+ads[4:7], 8: ads, 7: ads[1:]}
    backgrounds = ["accidentals","alpha_neutron","amc","fast_neutrons","lithium_helium"]
    detectors = array(base+"daily_detector_data")
    reactors = array("neutrino_rate")
    cores = ["R"+str(i) for i in range(1,7)]
    assert set(reactors.files) == set(cores)
    distances = parameters("baselines")["baseline"]
    corrections = parameters("detector_n_protons_correction")["n_protons_correction"]
    spectra, rates, exposure, paths = [], [], [], []
    totals = dict.fromkeys(ads,0)
    for period, group in active.items():
        key = str(period)+"AD"
        name = base+"ibd_spectra_"+key
        obs = array(name)
        bg = array(base+"background_spectra_"+key)
        assert sorted(obs.files) == ["ibd_spectrum_"+a for a in group]
        rate = {r["Label"]:r for r in table(base+"background_rates.tsv/dayabay_background_rates_"+key)}
        for ad in group:
            daily = detectors[ad]
            live = daily["livetime"]
            eff = daily["eff_livetime"]
            selected = daily["n_det"] == period
            np.testing.assert_allclose(eff,live*daily["eff"], rtol=1e-10)
            valid = np.array([ad in active.get(p,[]) for p in daily["n_det"]])
            assert np.all(eff[~valid] == 0) and np.all(eff >= 0)
            acc = np.sum(daily["rate_accidentals"][selected]*eff[selected])/86400
            assert np.isfinite(acc) and acc>=0
            exposure.append([period,ad,live[selected].sum()/86400,eff[selected].sum()/86400,corrections[ad],acc])
            for core in cores:
                wk = reactors[core]
                idx = np.searchsorted(wk["start_utc"],daily["start_utc"],side="right")-1
                assert (idx >= 0).all() and (daily["end_utc"] <= wk["end_utc"][idx]).all()
                assert np.all(wk["start_utc"][1:] == wk["end_utc"][:-1])
                assert np.all((wk["n_det"][idx]==daily["n_det"]) | (eff==0))
                flux = wk["neutrino_rate_per_s"][idx]
                assert np.all(np.isfinite(flux) & (flux>=0))
                paths.append([period,ad,core,distances[ad][core],np.sum(eff[selected]*flux[selected])])

            hist = obs["ibd_spectrum_"+ad]
            counts = hist["N"].astype(int)
            np.testing.assert_array_equal(hist["N"],counts)
            second = table(name+".tsv/ibd_spectrum_"+ad)
            np.testing.assert_array_equal(counts,[float(row["N"]) for row in second])
            assert (counts>=0).all() and counts[:14].sum()==0
            totals[ad] += counts.sum()
            shapes = []
            for source in backgrounds:
                h = bg["spectrum_shape_"+source+"_"+ad]
                for edge in ("E_min_MeV","E_max_MeV"):
                    np.testing.assert_array_equal(h[edge],hist[edge])
                assert min(h["N"])>=0 and h["N"][:14].sum()==0
                np.testing.assert_allclose(h["N"].sum(),1,rtol=1e-8)
                shapes.append(h["N"])
                pair = [float(rate[source+"_"+field][ad]) for field in ("rate","uncertainty")]
                assert min(pair)>=0
                if source != "accidentals":
                    f = "background_rates_"+("uncorrelated" if source=="alpha_neutron" else "correlated")
                    np.testing.assert_allclose(pair,parameters(f)[source][key][ad],rtol=1e-6)
                rates.append([period,ad,source,*pair])
            for i,n in enumerate(counts):
                lo,hi = i/20,(i+1)/20
                assert abs(hist["E_min_MeV"][i]-lo)<1e-10 and abs(hist["E_max_MeV"][i]-hi)<1e-10
                spectra.append([period,ad,i,lo,hi,n,*[h[i] for h in shapes]])

    summary = pdf("2211.14988").split("TABLE I. Summary")[1]
    obs_total = list(map(int,re.search(r"ν e candidates(.*)",summary)[1].split()))
    live_total = list(map(float,re.search(r"DAQ live time .*?days\](.*)",summary)[1].split()))
    assert list(totals.values())==obs_total
    np.testing.assert_allclose([sum(r[2] for r in exposure if r[1]==a) for a in ads],live_total,atol=.001,rtol=0)
    emit("spectra","period ad bin low high candidates "+" ".join(backgrounds),spectra,5040)
    emit("rates","period ad source per_day sigma_day",rates,105)
    emit("exposure","period ad live_days effective_days proton_factor daily_accidentals",exposure,21)
    emit("paths","period ad core metres emitted",paths,126)
    response = array("detector_lsnl_curves")
    labels = ["nominal","pull0","pull1","pull2","pull3"]
    energies = response["nominal"]["E_MeV"]
    for k in labels:
        np.testing.assert_allclose(response[k]["E_MeV"],energies)
    emit("nonlinearity","MeV "+" ".join(labels),list(zip(energies,*[response[k]["f"] for k in labels])),458)
    iav = array("detector_iav_matrix")["iav_matrix"]
    np.testing.assert_allclose(iav.sum(axis=0),np.r_[np.zeros(20),np.ones(220)],atol=1e-9)
    assert iav.shape==(240,240) and np.all(iav>=0)
    emit("iav"," ".join(f"in{i}" for i in range(240)),iav,240)
    p = param("detector_relative")
    d = p["parameters"]["detector_relative"]
    resolution = parameters("detector_eres")["eres"]
    controls = [[k,*resolution[k]] for k in ("a_nonuniform","b_stat","c_noise")]
    controls += [[k,*d[k]] for k in ("efficiency_factor","energy_scale_factor")]
    controls += [["thermal_power",*parameters("reactor_thermal_power_uncertainty")["thermal_power_scale"]],
                 ["accidental_scale",*parameters("background_rate_scale_accidentals")["accidentals"]]]
    emit("controls","parameter nominal sigma_percent",controls,7)
    edges = z.read(root+"tsv/parameters/final_erec_bin_edges.tsv").decode().splitlines()[1:]
    emit("edges","edge_MeV",[[x] for x in edges],27)
    z.close()


def t2k():
    text = pdf("1311.4750")
    cutflow = text.split("TABLE I. The expected number")[1].split("ing from the fit of each")[0]
    stages = ("fv","fcfv","single","electron","momentum","no_decay","energy","pi0_veto")
    keys = ("Interactions in FV","FCFV","+Single-ring","+e-like PID","+pe >","+No decay-e","+Eνrec","+Non-π")
    rows = []
    for stage,key in zip(stages,keys,strict=True):
        line, = [line for line in cutflow.splitlines() if key in line]
        fields = line.split()[-6:]
        assert all(re.fullmatch(r"\d+\.\d",x) for x in fields[1:])
        assert fields[0]=="-" if stage=="fv" else fields[0].isdigit()
        assert abs(sum(map(float,fields[1:5]))-float(fields[-1]))<.251
        rows.append([stage,*fields])
    # Cross-check an overlapping publication. Values can differ in their last printed digit.
    later = pdf("1502.01550").split("TABLE XIV: Event reduction")[1].split("TABLE XV:")[0]
    lines = [line.split()[-5:] for line in later.splitlines() if re.search(r"(?:\s+\d+\.\d\d){5}\s*$",line)]
    for row,line in zip(rows,lines,strict=True):
        np.testing.assert_allclose(np.array(row[2:],float),np.array(line,float)[[4,1,2,3,0]],atol=.101,rtol=0)
    assert rows[-1][1]==re.search(r"After all cuts (\d+) events remain",later)[1]
    emit("selection","stage observed appearance_cc mu_cc beam_e_cc nc total_mc",rows,8)
    block = text.split("TABLE II. The uncertainty")[1].split("Additional SK systematic")[0]
    terms = ["Beam flux and near detector","(w/o ND280 constraint)","Uncorrelated ν interaction","Far detector and FSI+SI+PN","Total"]
    errors = []
    for term,label in zip(terms,["beam_near","beam_no_near","unshared_xsec","far_transport","total"],strict=True):
        line, = [line for line in block.splitlines() if term in line]
        pair = re.findall(r"\d+\.\d+",line.split(term)[1])
        assert len(pair)==2
        errors.append([label,*pair])
    emit("errors","component nominal_pct null_pct",errors,5)

    null = re.search(r"the (\d+\.\d+)±(\d+\.\d+) expected",text)
    pdg = pdf("2012").split("DCHZ Chooz reactors")
    section = next(b for b in pdg if re.search(r"OUR AVERAGE\s+\d+\.\d+± .*?ABE\s+12\s*$",b))
    average = re.findall(r"(\d+\.\d+)±\s+(\d+\.\d+) OUR AVERAGE",section)[-1]
    assert average == re.search(r"(\d+\.\d+) and (\d+\.\d+) are the averaged value",text).groups()
    mu = pdf("1308.0465")
    mixing = re.search(r"mixing angle sin2 \(θ23 \) = (\d+\.\d+) ± (\d+\.\d+)",mu)
    splitting = re.search(r"mass splitting .*? = (\d+\.\d+)\+(\d+\.\d+)\s+−(\d+\.\d+) × 10",mu)
    emit("inputs","parameter value minus plus",[
        ["null_events",null[1],null[2],null[2]],
        ["reactor_sin2_2theta13",average[0],average[1],average[1]],
        ["mu_sin2_theta23",mixing[1],mixing[2],mixing[2]],
        ["mu_abs_dm32_milli",splitting[1],splitting[3],splitting[2]]],4)


if __name__ == "__main__":
    if len(sys.argv)!=3 or not __debug__:
        raise SystemExit("Use python -B extract.py RAW_DIR NEW_OUTPUT_DIR with assertions enabled")
    raw, dest = map(Path,sys.argv[1:])
    dest.mkdir()
    t2k()
    dayabay()
