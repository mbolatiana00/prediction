from django.shortcuts import render

# Create your views here.
from django.http import JsonResponse
from django.shortcuts import render

from market.models import OilPrice
from prediction.models import Prediction


def index(request):
    return render(request, "dashboard/index.html")


def dashboard_data(request):
    """Endpoint JSON consommé en polling par le frontend."""
    code = request.GET.get("code", "BRENT_CRUDE_USD")
    limit = int(request.GET.get("limit", 100))

    prices_qs = (
        OilPrice.objects.filter(code=code)
        .order_by("-fetched_at")[:limit]
    )
    prices = list(reversed(prices_qs))  # ordre chronologique croissant

    predictions_qs = (
        Prediction.objects.filter(code=code)
        .order_by("-created_at")[:limit]
    )
    predictions = list(reversed(predictions_qs))

    data = {
        "code": code,
        "prices": [
            {
                "fetched_at": p.fetched_at.isoformat(),
                "price": float(p.price),
            }
            for p in prices
        ],
        "predictions": [
            {
                "created_at": pr.created_at.isoformat(),
                "last_known_at": pr.last_known_at.isoformat(),
                "predicted_price": float(pr.predicted_price),
            }
            for pr in predictions
        ],
        "latest_price": float(prices[-1].price) if prices else None,
        "latest_prediction": float(predictions[-1].predicted_price) if predictions else None,
    }
    return JsonResponse(data)

from market.models import OilPriceCandle
def candles_data(request):
    code = request.GET.get("code", "BRENT_CRUDE_USD")
    interval = request.GET.get("interval", "1h")
    limit = int(request.GET.get("limit", 200))

    qs = OilPriceCandle.objects.filter(code=code, interval=interval).order_by("-period_start")[:limit]
    candles = list(reversed(qs))

    return JsonResponse({
        "candles": [
            {
                "period_start": c.period_start.isoformat(),
                "open": float(c.open),
                "high": float(c.high),
                "low": float(c.low),
                "close": float(c.close),
            }
            for c in candles
        ]
    })

def candles_data(request):
    code = request.GET.get("code", "BRENT_CRUDE_USD")
    interval = request.GET.get("interval", "1h")
    limit = int(request.GET.get("limit", 200))

    qs = OilPriceCandle.objects.filter(code=code, interval=interval).order_by("-period_start")[:limit]
    candles = list(reversed(qs))

    return JsonResponse({
        "candles": [
            {
                "period_start": c.period_start.isoformat(),
                "open": float(c.open),
                "high": float(c.high),
                "low": float(c.low),
                "close": float(c.close),
                "tick_count": c.tick_count,
            }
            for c in candles
        ]
    }) 