# Task Management API — Deploy and Observe

ESOF401 dönem projesi için FastAPI ile yazılmış küçük bir görev API’si. Çalışma; Docker, GitHub Actions ve Prometheus/Grafana kullanır. Görev verileri bellekte tutulur; API konteyneri yeniden başlatılırsa silinir.

## Mimari ve veri akışı

```mermaid
flowchart LR
  Dev[Git push / pull request] -->|checkout, pytest, image build| Actions[GitHub Actions]
  User[API client] -->|HTTP :8000| API[FastAPI]
  API -->|JSON logs stdout| Logs[Docker logs]
  Prom[Prometheus :9090] -->|scrape /metrics| API
  Graf[Grafana :3000] -->|PromQL| Prom
```

GitHub Actions kodu test eder ve Docker imajını oluşturur. Compose API, Prometheus ve Grafana’yı yerel ağda çalıştırır; Prometheus API’den metrikleri çeker, Grafana hazır dashboard’da gösterir. JSON loglar standart çıktıya yazılır ve `docker compose logs api` ile izlenir.

## Başlatma

Docker Desktop (Docker Compose eklentisiyle) gerekir. `.env` dosyası yoksa `.env.example` dosyasını `.env` olarak kopyalayın. Dosya zaten varsa içeriğini koruyun ve `GRAFANA_ADMIN_USER` ile `GRAFANA_ADMIN_PASSWORD` değerlerini ekleyin; parolayı yerel bir değerle değiştirin. `.env` Git tarafından yok sayılır.

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
# mevcut .env varsa gerekli Grafana değişkenlerini ekleyin/düzenleyin
docker compose up --build -d
docker compose ps
```

Servisler:

| Servis | Adres | Kullanım |
|---|---|---|
| Task API / Swagger | http://localhost:8000/docs | CRUD API ve interaktif dokümantasyon |
| Health | http://localhost:8000/health | Uygulama durumu |
| Prometheus | http://localhost:9090 | Hedef durumu ve PromQL |
| Grafana | http://localhost:3000 | Otomatik provision edilmiş dashboard |

Grafana giriş bilgileri `.env` içindeki `GRAFANA_ADMIN_USER` ve `GRAFANA_ADMIN_PASSWORD` değerleridir. Dashboard: **Task API / Task Management API — Overview**. Metrik toplama ve panellerin dolması için birkaç istek gönderin:

```powershell
Invoke-RestMethod http://localhost:8000/health
Invoke-RestMethod -Method Post -Uri http://localhost:8000/tasks -ContentType 'application/json' -Body '{"title":"Demo task","description":"metrics üret"}'
Invoke-RestMethod http://localhost:8000/tasks
Invoke-RestMethod http://localhost:8000/tasks/999 # 404 ve warning logu üretir
```

İstek/hata logları JSON biçiminde stdout’a gider; `request_id`, HTTP metodu, route, durum kodu ve süre alanlarını içerir. Logları görmek için `docker compose logs -f api` çalıştırın. Durdurmak için `docker compose down`; kalıcı Prometheus/Grafana verilerini de silmek için `docker compose down -v` kullanın.

## API uçları

| Yöntem | Yol | Açıklama |
|---|---|---|
| POST | `/tasks` | Görev oluşturur |
| GET | `/tasks` | Görevleri listeler |
| GET | `/tasks/{task_id}` | Tek görevi döndürür |
| PATCH | `/tasks/{task_id}` | Görevi kısmi günceller |
| DELETE | `/tasks/{task_id}` | Görevi siler |
| GET | `/health` | Sağlık kontrolü |
| GET | `/metrics` | Prometheus metrikleri |

## Test

Sanal ortamı etkinleştirip bağımlılıkları kurun ve testleri çalıştırın:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
pytest -q
```

## Araç seçimi ve önemli yapılandırma satırları

- **Docker + Compose (paketleme):** API ve izleme servislerini aynı komutla tekrarlanabilir biçimde ayağa kaldırır. Jenkins/tek tek yerel kurulum yerine Compose seçildi; küçük proje için kurulumu daha az ve servis bağımlılıkları görünür.
- **GitHub Actions (CI/CD):** Her push ve pull request’te test job’ı çalışır; `needs: test` ile image build job’ı test başarılı olduktan sonra başlar. Jenkins yerine seçildi çünkü workflow depo içinde sürümlenir ve ek sunucu gerektirmez.
- **Prometheus + Grafana (izleme):** Prometheus `/metrics` uç noktasını 5 saniyede bir scrape eder; Grafana PromQL ile istek hızı, p95 gecikme ve hata oranını gösterir. ELK/Loki yerine bu ikili seçildi çünkü ihtiyaç metrik ve dashboard; ayrı log depolama servisi gerektirmeden uygulama JSON logları Docker stdout’unda aranabilir.

`Dockerfile`: `python:3.12-slim` küçük çalışma tabanı sağlar; `USER nobody` uygulamayı root olmayan kullanıcıyla başlatır. `prometheus.yml`: `scrape_interval: 5s` örnek toplama sıklığı, `targets: ["api:8000"]` ise Compose servis DNS adıyla API hedefidir. Grafana datasource dosyası Prometheus’u `http://prometheus:9090` adresinden varsayılan kaynak yapar; dashboard provisioning dosyası JSON panellerini otomatik yükler. Dashboard sorguları `rate(http_requests_total[1m])`, histogram bucket’larından `histogram_quantile(0.95, ...)` ve 4xx/5xx oranını hesaplar. Compose’daki `${GRAFANA_ADMIN_PASSWORD:?...}` parolayı kaynak koda gömmek yerine ortamdan zorunlu alır. Workflow’daki `needs: test` hatalı kodun image build aşamasına geçmesini engeller.

## Kurulum notları ve sınırlamalar

Başlangıç deposunda API prototipi ile kullanılmayan PostgreSQL dosyaları vardı; bu küçük ödevde kalıcı veritabanı yerine bellek içi görev deposu seçildi, böylece Compose yalnızca gerekli servisleri içeriyor. Kurulumda PDF metin çıkarımı için eksik olan `pypdf` aracı yerel sanal ortama eklendi; uygulamanın runtime gereksinimi değildir. Dashboard ve CI yapılandırmaları repoda hazırdır. Docker daemon’ı bu geliştirme oturumunda çalıştırılmadığından gerçek Compose başlangıcı ve ekran görüntüsü kanıtı burada doğrulanmadı; `docker compose up --build -d` ve demo istekleriyle kanıt üretin.

## Teslim öncesi

PDF ayrıca herkese açık GitHub deposu ve `Name_Surname_StudentID_ESOF401_Final.docx` biçiminde 10–15 sayfalık rapor ister; bu depo değişiklikleri bu dış teslimleri yayımlamaz/oluşturmaz. Rapora mimariyi, yukarıdaki araç gerekçelerini, kendi pipeline ve Grafana ekran görüntülerinizi, ad/öğrenci numaranızı ve kullandığınız AI yardımını ekleyin. Dashboard ekranında öğrenci kimliği isteniyor; dashboard başlığı/etiketi kanıt almadan önce size ait kimlikle güncellenmelidir.
