import os
import joblib
import pandas as pd
import pytest
from fastapi.testclient import TestClient
import src.app as app_module
from  src.app import app

client = TestClient(app)

#les tests ecrivent dans des csv temporaires, pas dans les vrais
@pytest.fixture(autouse=True)
def csv_temporaires(tmp_path, monkeypatch):
    monkeypatch.setattr(app_module, "HISTORY_FILE", str(tmp_path / "history.csv"))
    monkeypatch.setattr(app_module, "PRODUCTION_FILE", str(tmp_path / "production.csv"))

#test api si elle repond
def test_api():
    res = client.get("/docs")
    assert res.status_code == 200

#test modele 
def test_model():
    model_path = "models/model.pkl"
    assert os.path.exists(model_path), "Fichier introuvable"

    model = joblib.load(model_path)
    assert model is not None
    #verification que l'objet a une methode predict
    assert hasattr(model, "predict"), "L' objet n'a pas un modele valide"

#test prediction
def test_prediction():
    payload = {
        "sw_gi01_in_oct": 154200.0,
        "sw_gi01_out_oct": 98400.0,
        "sw_gi01_discards": 0.0,
        "sw_gi02_in_oct": 45200.0,
        "sw_gi02_out_oct": 112000.0,
        "sw_gi02_discards": 0.0,
        "pf_em0_in_oct": 199400.0,
        "pf_em0_out_oct": 210400.0,
        "pf_em1_in_oct": 85000.0,
        "pf_em1_out_oct": 64000.0,
        "pf_em2_in_oct": 12000.0,
        "pf_em2_out_oct": 9500.0,
        "pf_em3_in_oct": 0.0,
        "pf_em3_out_oct": 0.0,
        "pf_total_discards": 0.0,
        "pkt_count": 450,
        "pkt_rate": 45.0,
        "total_bytes": 285000,
        "mean_iat": 0.022,
        "std_iat": 0.015,
        "syn_ratio": 0.05,
        "rst_ratio": 0.01,
        "tcp_retx_ratio": 0.002,
        "mean_tcp_win": 64240.0,
        "dst_port_entropy": 1.85,
        "unique_src_ips": 12

    }    
    res = client.post("/predict", json=payload)
    assert res.status_code == 200
    data = res.json()
    #verification reponse contient le cle de retour status, confidence, label
    assert "label" in data
    assert "status" in data
    assert "confidence" in data

    #verification que la prediction est enregistree dans les deux csv
    assert len(pd.read_csv(app_module.HISTORY_FILE)) == 1
    assert len(pd.read_csv(app_module.PRODUCTION_FILE)) == 1

    #verification que le dashboard affiche cette prediction
    dashboard = client.get("/api/dashboard").json()
    assert dashboard["total"] == 1
    assert dashboard["recent"][0]["status"] == data["status"]
   

#test pour les donnee invalides
def test_invalide():
    bad_payload = {"mauvais_variable": "texte_aulieu_nb"}
    res = client.post("/predict", json=bad_payload)

    assert res.status_code == 422  # fatsapi et pydantic doit automatiquement renvoyer erreur 422   
