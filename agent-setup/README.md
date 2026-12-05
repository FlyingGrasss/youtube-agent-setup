# OpenCode kurulum paketi

Bu klasör, bu çalışma alanında kullanılan OpenCode ayarlarını başka bir Windows bilgisayarına taşımak içindir. Kurulum yalnızca kopyalama yapar; API anahtarı istemez veya kaydetmez.

## Kurulum ne yapar?

- 6 ajanı (`orchestrator`, `big-orchestrator`, `planner`, `worker`, `reviewer`, `desktop`) kurar. Modeller sabitlenmemiştir; ajanlar sizin seçtiğiniz modeli kullanır.
- 18 beceriyi (`skills/<ad>/SKILL.md` + `scripts/` ve `references/` dosyaları) ve 3 komutu (`baseline`, `calibrate-reviewer`, `spend`) kurar.
- `windows-mcp` MCP sunucusunu tanımlayan `opencode.jsonc` dosyasını oluşturur. Sizde zaten bir `opencode.jsonc` varsa ona dokunmaz; yanına `opencode.template.jsonc` koyar ve siz birleştirirsiniz.
- Gerekli klasörleri hazırlar: `elraenn\.harness\models`, `elraenn\original clips\Elraenn`, `elraenn\original clips\RRaenee`, `elraenn\results after editing\final versions`.
- Eksikse `elraenn\.harness\urls.txt` dosyasını örnek listeden oluşturur.
- Python paketlerini (`yt-dlp`, `opencv-python-headless`, `numpy`, `pillow`, `imageio-ffmpeg`, `scenedetect`, `google-api-python-client`, `google-auth-oauthlib`) kurar. NVIDIA varsa CUDA PyTorch + spandrel'ı teklif eder ve eksik Real-ESRGAN modelini indirir.

## Çalıştırma

PowerShell'i açın, bu klasörün içine girin ve şunu yazın:

```powershell
cd <youtube-klasörünüz>
powershell -ExecutionPolicy Bypass -File .\agent-setup\install.ps1
```

Varsayılan **Global**'dır: dosyalar `%USERPROFILE%\.config\opencode` altına konur, bütün projelerde görünür.

Sadece bu proje için kurmak isterseniz:

```powershell
powershell -ExecutionPolicy Bypass -File .\agent-setup\install.ps1 -Scope Project
```

Bu, dosyaları repo kökündeki `.opencode` altına koyar. Aynı komutu tekrar çalıştırmak güvenlidir; mevcut `opencode.jsonc`, `urls.txt` ve indirilmiş modeller korunur.

## Ön koşullar

- Python 3 (`python --version` çalışmalı).
- `uv`/`uvx`: kurulum `Get-Command uvx` ile tam yolu bulur; bulamazsa `"uvx"` bırakır ve uyarır. uv'yi <https://docs.astral.sh/uv/> adresinden kurabilirsiniz.
- Node.js: `DOWNLOAD.bat` içindeki yt-dlp, video indirirken Node kullanır.
- NVIDIA GPU: yalnızca `RENDER NEW.bat` için gerekir. NVIDIA yoksa kurulum GPU paketlerini ve modeli atlar; `DOWNLOAD.bat` ve `SPLIT.bat` yine çalışır.

## Kurulumu doğrulama

1. OpenCode App'i bu klasörde açın.
2. `/mcps` yazın: `windows-mcp` bağlı (connected) görünmeli. Görünmüyorsa config'i `/reload` ile yenileyin.
3. `/connect` yazın ve kullanmak istediğiniz model sağlayıcısında oturum açın. Kimlik bilgileri OpenCode'un kendi oturumunda saklanır; bu paket hiçbir anahtar dosyaya yazmaz.
4. İlk deneme olarak `/baseline` veya `DOWNLOAD.bat` çalıştırın.

Ajanlar artık sizin oturumunuzdaki modeli kullanır; bu pakette `model:` satırı yoktur.
