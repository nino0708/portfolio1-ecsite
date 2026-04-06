#!/bin/bash
# ================================================================
# NEXUS SHOP - EC2デプロイスクリプト
# Amazon Linux 2023 / Ubuntu 22.04 対応
# 使い方: chmod +x deploy.sh && sudo ./deploy.sh
# ================================================================

set -e  # エラー時に停止

DOMAIN="your-domain.com"          # ← 自分のドメインに変更
APP_DIR="/var/www/ec-site"
SERVICE_NAME="ec-site"

echo "================================================"
echo " NEXUS SHOP デプロイ開始"
echo "================================================"

# ===== 1. システムパッケージの更新 =====
echo "[1/8] システムパッケージの更新..."
if command -v dnf &> /dev/null; then
    # Amazon Linux 2023
    sudo dnf update -y
    sudo dnf install -y python3 python3-pip nginx git
elif command -v apt-get &> /dev/null; then
    # Ubuntu
    sudo apt-get update -y
    sudo apt-get install -y python3 python3-pip nginx git
fi

# ===== 2. アプリディレクトリの作成 =====
echo "[2/8] アプリディレクトリの準備..."
sudo mkdir -p ${APP_DIR}/backend
sudo mkdir -p ${APP_DIR}/frontend
sudo chown -R ec2-user:ec2-user ${APP_DIR}

# ===== 3. バックエンドのセットアップ =====
echo "[3/8] バックエンドのセットアップ..."
cp -r ./backend/* ${APP_DIR}/backend/
cd ${APP_DIR}/backend
pip3 install -r requirements.txt --user

# ===== 4. フロントエンドのデプロイ =====
echo "[4/8] フロントエンドのデプロイ..."
cp -r ./frontend/* ${APP_DIR}/frontend/

# API_BASEをドメインに書き換え
sed -i "s|http://localhost:8000/api|https://${DOMAIN}/api|g" \
    ${APP_DIR}/frontend/js/common.js

echo "✅ API_BASE を https://${DOMAIN}/api に変更しました"

# ===== 5. systemdサービスの設定 =====
echo "[5/8] systemdサービスの設定..."
sudo cp ./ec-site.service /etc/systemd/system/${SERVICE_NAME}.service
sudo systemctl daemon-reload
sudo systemctl enable ${SERVICE_NAME}
sudo systemctl restart ${SERVICE_NAME}
echo "✅ FastAPIサービス起動完了"

# ===== 6. Nginxの設定 =====
echo "[6/8] Nginxの設定..."
sudo cp ./nginx/ec-site.conf /etc/nginx/conf.d/${SERVICE_NAME}.conf

# ドメイン名を書き換え
sudo sed -i "s/your-domain.com/${DOMAIN}/g" \
    /etc/nginx/conf.d/${SERVICE_NAME}.conf

sudo nginx -t
sudo systemctl enable nginx
sudo systemctl restart nginx
echo "✅ Nginx起動完了"

# ===== 7. DynamoDBテーブルの作成（初回のみ） =====
echo "[7/8] DynamoDBテーブルのセットアップ..."
read -p "DynamoDBテーブルを新規作成しますか？（初回のみ）[y/N]: " create_tables
if [[ "$create_tables" =~ ^[Yy]$ ]]; then
    cd ${APP_DIR}/backend
    python3 setup_dynamodb.py
fi

# ===== 8. Let's Encrypt SSL証明書の取得（オプション） =====
echo "[8/8] SSL証明書のセットアップ..."
read -p "Let's EncryptでSSL証明書を取得しますか？[y/N]: " setup_ssl
if [[ "$setup_ssl" =~ ^[Yy]$ ]]; then
    if command -v dnf &> /dev/null; then
        sudo dnf install -y certbot python3-certbot-nginx
    else
        sudo apt-get install -y certbot python3-certbot-nginx
    fi
    sudo certbot --nginx -d ${DOMAIN} -d www.${DOMAIN}
    sudo systemctl reload nginx
    echo "✅ SSL証明書取得完了"
fi

echo ""
echo "================================================"
echo " デプロイ完了！"
echo " アクセス: http://${DOMAIN}"
echo "================================================"

# ステータス確認
echo ""
echo "--- サービス状態 ---"
sudo systemctl status ${SERVICE_NAME} --no-pager -l
