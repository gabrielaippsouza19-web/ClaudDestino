#!/usr/bin/env python3
"""
create_campaign_marco.py
========================
Cria a campanha "Campanhas - Março | Campanha de Vendas" na Meta Ads API.

Estrutura (ABO 1-1-3):
  1 Campanha  ── OUTCOME_SALES / ACTIVE
  └─ 1 Conjunto de Anúncios ── Lagoa Nova | Mulheres 35-50 | Advantage+
       ├─ Anúncio 1 — Rosto Cansado
       ├─ Anúncio 2 — Rosto Perdeu Definição
       └─ Anúncio 3 — Harmonização Facial

Pré-requisitos:
  1. Adicione META_ACCESS_TOKEN no arquivo .env
  2. Salve os 3 criativos no mesmo diretório com os nomes:
       criativo_1_rosto_cansado.jpg
       criativo_2_rosto_definicao.jpg
       criativo_3_harmonizacao_facial.jpg
  3. Execute: python create_campaign_marco.py

Todos os objetos são criados com status ACTIVE (campanha ao vivo).
"""

import json
import os
import sys
import time

import requests
from dotenv import load_dotenv

load_dotenv()

# ── Configurações ─────────────────────────────────────────────────────────────
ACCESS_TOKEN  = os.getenv("META_ACCESS_TOKEN")
BASE_URL      = "https://graph.facebook.com/v19.0"

AD_ACCOUNT_ID = "act_1663086085142692"
PAGE_ID       = "541226762416746"
WEBSITE_URL   = "https://dranatalicunha.com.br/"
PIXEL_ID      = "970030892122050"
PIXEL_EVENT   = "EntrouemContato"   # evento customizado

# Orçamento lifetime: R$ 3.000,00 = 300.000 centavos
LIFETIME_BUDGET_CENTS = 300_000

# Campanha expira em 30 dias (ajuste conforme necessário)
END_TIME = int(time.time()) + (30 * 24 * 3600)

# ── Criativos ─────────────────────────────────────────────────────────────────
CREATIVES = [
    {
        "image_path": "criativo_1_rosto_cansado.jpg",
        "ad_name": "Anúncio 1 - Rosto Cansado",
        "primary_text": (
            "Seu rosto parece sempre cansado? "
            "Planejamento facial completo para devolver leveza e proporção ao seu rosto. ✨"
        ),
        "headline": "Agende sua avaliação gratuita",
    },
    {
        "image_path": "criativo_2_rosto_definicao.jpg",
        "ad_name": "Anúncio 2 - Rosto Perdeu Definição",
        "primary_text": (
            "Seu rosto perdeu definição? "
            "Harmonização Full Face para equilibrar contornos com naturalidade e resultado real. ✨"
        ),
        "headline": "Fale com nossa equipe agora",
    },
    {
        "image_path": "criativo_3_harmonizacao_facial.jpg",
        "ad_name": "Anúncio 3 - Harmonização Facial",
        "primary_text": (
            "Reposicionamento estratégico para recuperar harmonia e proporção facial. "
            "Veja os resultados reais dos nossos pacientes. ✨"
        ),
        "headline": "Agende sua avaliação hoje",
    },
]

# ── Helpers ───────────────────────────────────────────────────────────────────

def api_post(endpoint: str, data: dict) -> dict:
    """Faz POST na Graph API e encerra se houver erro."""
    url = f"{BASE_URL}/{endpoint}"
    data["access_token"] = ACCESS_TOKEN
    response = requests.post(url, data=data)
    result = response.json()
    if "error" in result:
        code = result["error"].get("code", "?")
        msg  = result["error"].get("message", "")
        print(f"\n  [ERRO {code}] {msg}")
        sys.exit(1)
    return result


def upload_image(image_path: str) -> str:
    """Faz upload de uma imagem e retorna o hash."""
    url = f"{BASE_URL}/{AD_ACCOUNT_ID}/adimages"
    with open(image_path, "rb") as f:
        files = {"filename": (os.path.basename(image_path), f, "image/jpeg")}
        resp  = requests.post(url, files=files, data={"access_token": ACCESS_TOKEN})
    result = resp.json()
    if "error" in result:
        print(f"\n  [ERRO upload] {result['error']['message']}")
        sys.exit(1)
    # A API retorna {"images": {"<filename>": {"hash": "...", ...}}}
    images = result.get("images", {})
    for _key, val in images.items():
        return val["hash"]
    print(f"\n  [ERRO] Hash da imagem não encontrado na resposta: {result}")
    sys.exit(1)

# ── Etapas de criação ─────────────────────────────────────────────────────────

def create_campaign() -> str:
    print("1. Criando campanha...")
    result = api_post(f"{AD_ACCOUNT_ID}/campaigns", {
        "name": "Campanhas - Março | Campanha de Vendas",
        "objective": "OUTCOME_SALES",
        "status": "ACTIVE",
        "special_ad_categories": "[]",
    })
    campaign_id = result["id"]
    print(f"   ✓ ID: {campaign_id}")
    return campaign_id


def create_adset(campaign_id: str) -> str:
    print("2. Criando conjunto de anúncios...")

    # Segmentação: Mulheres 35-50 | Lagoa Nova, Natal-RN (raio 3 km)
    targeting = json.dumps({
        "age_min": 35,
        "age_max": 50,
        "genders": [2],          # 1 = Masculino | 2 = Feminino
        "geo_locations": {
            "custom_locations": [
                {
                    "latitude": -5.8233,
                    "longitude": -35.2028,
                    "radius": 3,
                    "distance_unit": "kilometer",
                }
            ],
            "location_types": ["home", "recent"],
        },
        # Advantage+ Placements: não restringimos publisher_platforms
        # para deixar a Meta otimizar automaticamente
    })

    promoted_object = json.dumps({
        "pixel_id": PIXEL_ID,
        "custom_event_type": "OTHER",
        "custom_event_str": PIXEL_EVENT,
    })

    result = api_post(f"{AD_ACCOUNT_ID}/adsets", {
        "name": "Conjunto - Lagoa Nova | Mulheres 35-50 | Advantage+",
        "campaign_id": campaign_id,
        "lifetime_budget": LIFETIME_BUDGET_CENTS,
        "end_time": END_TIME,
        "targeting": targeting,
        "optimization_goal": "OFFSITE_CONVERSIONS",
        "billing_event": "IMPRESSIONS",
        "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
        "destination_type": "WEBSITE",
        "promoted_object": promoted_object,
        "status": "ACTIVE",
    })
    adset_id = result["id"]
    print(f"   ✓ ID: {adset_id}")
    return adset_id


def create_ad_creative(image_hash: str, creative_data: dict) -> str:
    object_story_spec = json.dumps({
        "page_id": PAGE_ID,
        "link_data": {
            "image_hash": image_hash,
            "link": WEBSITE_URL,
            "message": creative_data["primary_text"],
            "name": creative_data["headline"],
            "call_to_action": {
                "type": "LEARN_MORE",
                "value": {"link": WEBSITE_URL},
            },
        },
    })

    result = api_post(f"{AD_ACCOUNT_ID}/adcreatives", {
        "name": f"Criativo - {creative_data['ad_name']}",
        "object_story_spec": object_story_spec,
    })
    return result["id"]


def create_ad(adset_id: str, creative_id: str, ad_name: str) -> str:
    result = api_post(f"{AD_ACCOUNT_ID}/ads", {
        "name": ad_name,
        "adset_id": adset_id,
        "creative": json.dumps({"creative_id": creative_id}),
        "status": "ACTIVE",
    })
    return result["id"]

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("=" * 60)
    print(" Meta Ads — Campanha de Março | Harmonização Facial")
    print("=" * 60)

    if not ACCESS_TOKEN:
        print("\nERRO: META_ACCESS_TOKEN não definido no arquivo .env")
        sys.exit(1)

    # Verificar arquivos de imagem antes de iniciar
    missing = [c["image_path"] for c in CREATIVES if not os.path.exists(c["image_path"])]
    if missing:
        print("\nERRO: Arquivo(s) de criativo não encontrado(s):")
        for f in missing:
            print(f"  - {f}")
        print("\nSalve as imagens no mesmo diretório com esses nomes e tente novamente.")
        sys.exit(1)

    # Etapa 1 — Campanha
    campaign_id = create_campaign()

    # Etapa 2 — Conjunto de Anúncios
    adset_id = create_adset(campaign_id)

    # Etapa 3 — Anúncios (upload + criativo + ad)
    print("3. Criando anúncios...")
    ads_created = []
    for i, creative_data in enumerate(CREATIVES, start=1):
        print(f"\n   [{i}/3] {creative_data['ad_name']}")

        print(f"     Upload: {creative_data['image_path']}...")
        image_hash = upload_image(creative_data["image_path"])
        print(f"     Hash: {image_hash}")

        print("     Criando criativo...")
        creative_id = create_ad_creative(image_hash, creative_data)
        print(f"     Criativo ID: {creative_id}")

        print("     Criando anúncio...")
        ad_id = create_ad(adset_id, creative_id, creative_data["ad_name"])
        print(f"     Anúncio ID : {ad_id}")

        ads_created.append({"name": creative_data["ad_name"], "ad_id": ad_id})

    # Resumo final
    print("\n" + "=" * 60)
    print(" CAMPANHA CRIADA COM SUCESSO! ✓")
    print("=" * 60)
    print(f"  Campanha ID  : {campaign_id}")
    print(f"  Conjunto ID  : {adset_id}")
    print(f"  Budget       : R$ 3.000,00 (lifetime, 30 dias)")
    print(f"  Segmentação  : Mulheres 35-50 | Lagoa Nova, Natal-RN (3 km)")
    print(f"  Posicionamentos: Advantage+")
    print(f"  Pixel        : {PIXEL_ID} → evento: {PIXEL_EVENT}")
    print(f"  CTA          : Saiba Mais → {WEBSITE_URL}")
    print()
    print("  Anúncios:")
    for ad in ads_created:
        print(f"    ✓ {ad['name']}  →  ID: {ad['ad_id']}")
    print()
    print("  Status: ACTIVE — Campanha no ar!")
    print("=" * 60)


if __name__ == "__main__":
    main()
