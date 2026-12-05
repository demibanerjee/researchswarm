from datetime import date
from engine.sources.social_extract import classify
def test_positive_and_deadline():
    r=classify("Hiring PhD student in nonlinear optics","Apply by 2027-01-01",date(2026,12,5))
    assert r=={"assessment":"possible_opportunity","category":"doctoral studentship","topics":["nonlinear optics"],"deadline":"2027-01-01"}
def test_not_a_job():
    assert classify("Quantum optics paper","PhD student published a paper")["assessment"]=="insufficient_evidence"
def test_closed():
    assert classify("Hiring postdoc in photonics","Applications closed")["assessment"]=="closed_or_expired"
def test_no_invented_deadline():
    assert classify("Hiring postdoc in quantum optics","Apply by January 4")["deadline"] is None
