import os

from flask import Flask, request, render_template, url_for

from open_meteo_plot import fetch_hourly_weather, plot_temperatures

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static'

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


@app.route('/', methods=['GET', 'POST'])
def index():
    image_url = None
    error = None

    if request.method == 'POST':
        try:
            lat = float(request.form.get('latitude', '').strip())
            lon = float(request.form.get('longitude', '').strip())
        except Exception:
            error = 'Invalid latitude or longitude'
            return render_template('index.html', image_url=None, error=error)

        tz = request.form.get('timezone') or 'Asia/Seoul'
        safe_name = f"temperature_{lat}_{lon}.png".replace('.', '_')
        out_path = os.path.join(app.config['UPLOAD_FOLDER'], safe_name)

        times, temps = fetch_hourly_weather(lat, lon, tz)
        if not times:
            error = 'No data returned from weather API'
            return render_template('index.html', image_url=None, error=error)

        plot_temperatures(times, temps, out_path)
        image_url = url_for('static', filename=safe_name)

    return render_template('index.html', image_url=image_url, error=error)


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
