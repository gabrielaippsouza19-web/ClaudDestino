import os
import requests
from dotenv import load_dotenv

load_dotenv()

ACCESS_TOKEN = os.getenv("META_ACCESS_TOKEN")
BASE_URL = "https://graph.facebook.com/v19.0"


def get_me():
    """Retorna informações do usuário/conta autenticada."""
    url = f"{BASE_URL}/me"
    params = {
        "fields": "id,name",
        "access_token": ACCESS_TOKEN,
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    return response.json()


def get_ad_accounts():
    """Lista as contas de anúncio vinculadas ao token."""
    url = f"{BASE_URL}/me/adaccounts"
    params = {
        "fields": "id,name,account_status,currency,timezone_name",
        "access_token": ACCESS_TOKEN,
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    return response.json()


def get_campaigns(ad_account_id: str):
    """Lista campanhas de uma conta de anúncio."""
    url = f"{BASE_URL}/{ad_account_id}/campaigns"
    params = {
        "fields": "id,name,status,objective,daily_budget,lifetime_budget",
        "access_token": ACCESS_TOKEN,
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    return response.json()


def get_campaign_insights(ad_account_id: str, date_preset: str = "last_30d"):
    """Retorna métricas (insights) das campanhas."""
    url = f"{BASE_URL}/{ad_account_id}/insights"
    params = {
        "fields": "campaign_name,impressions,clicks,spend,ctr,cpc,reach",
        "date_preset": date_preset,
        "level": "campaign",
        "access_token": ACCESS_TOKEN,
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    return response.json()


def main():
    print("=== Conectando à Meta Ads API ===\n")

    print("1. Informações da conta autenticada:")
    me = get_me()
    print(f"   ID: {me.get('id')}")
    print(f"   Nome: {me.get('name')}\n")

    print("2. Contas de anúncio disponíveis:")
    ad_accounts = get_ad_accounts()
    accounts = ad_accounts.get("data", [])
    if not accounts:
        print("   Nenhuma conta de anúncio encontrada.")
        return

    for acc in accounts:
        print(f"   - {acc.get('name')} (ID: {acc.get('id')}, Status: {acc.get('account_status')})")

    print()
    first_account = accounts[0]["id"]
    print(f"3. Campanhas da conta {first_account}:")
    campaigns = get_campaigns(first_account)
    camp_list = campaigns.get("data", [])
    if not camp_list:
        print("   Nenhuma campanha encontrada.")
    else:
        for camp in camp_list:
            print(f"   - {camp.get('name')} | Status: {camp.get('status')} | Objetivo: {camp.get('objective')}")

    print()
    print(f"4. Insights dos últimos 30 dias (conta {first_account}):")
    insights = get_campaign_insights(first_account)
    insight_list = insights.get("data", [])
    if not insight_list:
        print("   Sem dados de insights disponíveis.")
    else:
        for ins in insight_list:
            print(
                f"   - {ins.get('campaign_name')}: "
                f"Impressões={ins.get('impressions')}, "
                f"Cliques={ins.get('clicks')}, "
                f"Gasto=R${ins.get('spend')}, "
                f"CTR={ins.get('ctr')}%"
            )


if __name__ == "__main__":
    main()
