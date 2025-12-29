from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from .openmeteo import fetch_openmeteo_hourly
from .inference import predict_next_24h_from_latest_window
from .preprocess import HISTORY_WINDOW

@require_http_methods(["GET"])
def index(request):
    """
    Compute a single t+24h forecast for a fixed location/timezone and render it.
    No user input.
    """
    # Hardcode Boston (adjust if needed)
    return render(request, "forecast/index.html")

def process_input(request):
    if request.method == 'POST':
        lat = request.POST.get('latitude')
        lon = request.POST.get('longitude')
        try:
            df = fetch_openmeteo_hourly(lat, lon, hours=HISTORY_WINDOW + 48, timezone_str="America/New_York")
            if len(df) < HISTORY_WINDOW:
                return render(request, "forecast/index.html", {"error": f"Not enough data"})
            df['year'] = df['date'].apply(lambda x: x.year)
            df['time'] = df['date'].apply(lambda x: x.timestamp())
            df = df.drop('date', axis=1)
            latest_window = df.tail(HISTORY_WINDOW).values
            pred = predict_next_24h_from_latest_window(latest_window)
            context = {
                "latitude": lat,
                "longitude": lon,
                "timezone": "America/New_York",
                "forecast_horizon_hours": 24,
                "prediction": pred,
                "units": "°C",
            }
            return render(request, "forecast/index.html", context)
        except Exception as e:
            return render(request, "forecast/index.html", {"error": str(e)})
    else:
        return render(request, "forecast/index.html")
