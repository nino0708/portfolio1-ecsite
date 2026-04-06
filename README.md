# NEXUS SHOP - デプロイ手順書

## アーキテクチャ概要

```
ユーザー
  ↓ HTTPS
Route 53（ドメイン）
  ↓
ALB または EC2 直接
  ↓
EC2（Nginx → FastAPI）
  ↓
DynamoDB（各テーブル）
```

---

## 1. EC2インスタンスの準備

### 推奨スペック
| 項目 | 値 |
|------|-----|
| AMI | Amazon Linux 2023 |
| インスタンスタイプ | t3.small（ポートフォリオ用途） |
| ストレージ | gp3 / 20GB |

### セキュリティグループ インバウンドルール
| タイプ | ポート | ソース | 用途 |
|--------|--------|--------|------|
| HTTP | 80 | 0.0.0.0/0 | HTTP（HTTPSリダイレクト用） |
| HTTPS | 443 | 0.0.0.0/0 | 本番アクセス |
| SSH | 22 | 自分のIPのみ | 管理用（0.0.0.0/0は非推奨） |

※ FastAPIの8000番ポートは外部に開けないこと（Nginx経由のみ）

---

## 2. IAMロールの設定

1. IAMコンソール → ロールの作成
2. 信頼されたエンティティ: EC2
3. ポリシー: `iam/ec2-dynamodb-policy.json` の内容でカスタムポリシーを作成してアタッチ
4. EC2インスタンス → アクション → セキュリティ → IAMロールを変更

---

## 3. デプロイ手順

```bash
# 1. コードをEC2に転送
scp -i ~/.ssh/your-key.pem -r ./ec-site ec2-user@<EC2-IP>:~/

# 2. EC2にSSH接続
ssh -i ~/.ssh/your-key.pem ec2-user@<EC2-IP>

# 3. デプロイスクリプト実行
cd ~/ec-site
chmod +x deploy.sh
sudo ./deploy.sh
```

---

## 4. Route 53でドメイン設定

1. Route 53 → ホストゾーン → 対象ドメインを選択
2. レコードを作成
   - タイプ: A レコード
   - 値: EC2のElastic IP
   - TTL: 300

### Elastic IPの取得（推奨）
EC2コンソール → Elastic IP → 割り当て → EC2インスタンスに関連付け
※ Elastic IPなしだと再起動のたびにIPが変わるため必須

---

## 5. HTTPS設定（Let's Encrypt）

```bash
# certbotインストール
sudo dnf install -y certbot python3-certbot-nginx

# 証明書取得（ドメインのDNSが反映済みであること）
sudo certbot --nginx -d your-domain.com -d www.your-domain.com

# 自動更新の確認
sudo certbot renew --dry-run
```

---

## 6. 動作確認チェックリスト

- [ ] http://your-domain.com → 商品一覧が表示される
- [ ] ユーザー登録ができる
- [ ] ログイン・ログアウトができる
- [ ] 商品一覧・詳細が表示される
- [ ] カートに追加・数量変更・削除ができる
- [ ] 注文確定後にDynamoDBの ec_orders テーブルにデータが入る
- [ ] https://your-domain.com → SSL証明書が有効

---

## 7. ログ確認コマンド

```bash
# FastAPIのログ
sudo journalctl -u ec-site -f

# Nginxのアクセスログ
sudo tail -f /var/log/nginx/access.log

# Nginxのエラーログ
sudo tail -f /var/log/nginx/error.log

# サービス再起動
sudo systemctl restart ec-site
sudo systemctl restart nginx
```

---

## 8. DynamoDBテーブル構成

| テーブル名 | パーティションキー | ソートキー | GSI |
|-----------|------------------|-----------|-----|
| ec_users | user_id (S) | なし | email-index |
| ec_products | product_id (S) | なし | category-index |
| ec_cart | user_id (S) | product_id (S) | なし |
| ec_orders | order_id (S) | なし | user-id-index |



## インフラ構成図

![EC Site Architecture](./Documents/other/ec-site.png)