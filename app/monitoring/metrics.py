from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from django.http import HttpResponse

_COUNTERS = {}
_HISTOGRAMS = {}

def counter(name):
    if name not in _COUNTERS:
        _COUNTERS[name] = Counter(name, name)
    return _COUNTERS[name]

def histogram(name, buckets=None):
    if name not in _HISTOGRAMS:
        _HISTOGRAMS[name] = Histogram(name, name, buckets=buckets)
    return _HISTOGRAMS[name]

def metrics_view(_request):
    return HttpResponse(generate_latest(), content_type=CONTENT_TYPE_LATEST)

