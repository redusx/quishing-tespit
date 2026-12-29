"""Experimental backend adapter. No network access unless RDAP is explicitly requested."""
from pathlib import Path
import sklearn
import joblib
import v8_hibrit_duzeltilmis as v8
import birlesik_risk as risk
import rdap_analizi as rdap

class QuishingAnalyzer:
    def __init__(self):
        if sklearn.__version__ != '1.6.1':
            raise RuntimeError('scikit-learn 1.6.1 gerekli')
        self.model = joblib.load(v8.OUT / 'v8_metin.joblib')

    def analyze(self, url, use_rdap=False):
        feed, status = risk.read_feed(v8)
        base = v8.assess(self.model, url, feed)
        info = {'rdap_durum': 'kontrol_edilmedi', 'yas_gun': None}
        if use_rdap and base['karar'] != 'gecersiz':
            info = rdap.inspect(url)
        decision, reasons = risk.decide(base, info, status)
        return {'karar': decision, 'skor': base['skor'], 'tehdit': base['tehdit'],
                'liste_durumu': status, 'rdap': info, 'gerekceler': reasons,
                'deployment_ready': False, 'score_calibrated': False}
