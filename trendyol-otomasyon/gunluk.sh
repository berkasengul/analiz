#!/usr/bin/env bash
# Günlük otomatik çalışma: rakipleri tara → fiyatları güncelle → kâr raporu.
# cron örneği (her gün 09:15):  15 9 * * *  /yol/trendyol-otomasyon/gunluk.sh >> /yol/trendyol-otomasyon/veri/gunluk.log 2>&1
set -euo pipefail
cd "$(dirname "$0")"
echo "===== $(date '+%F %T') ====="
python3 ty.py rakip-tara
python3 ty.py fiyat-guncelle --uygula
python3 ty.py rapor --gun 7
