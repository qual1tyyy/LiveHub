import httpx

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render
from esports.models import *


def live(request):
    return render(request, "live.html")


def pick_first_url(streams):
    """Возвращает первую нормальную ссылку на трансляцию."""
    if not streams:
        return ""

    for stream in streams:
        if not stream:
            continue
        raw_url = stream.get("raw_url") or stream.get("url") or stream.get("embed_url")
        if raw_url:
            return raw_url

    return ""


def normalize_team(opponent_item):
    """Безопасно достаём команду из PandaScore opponents."""
    if not opponent_item:
        return None

    team = opponent_item.get("opponent") or opponent_item

    if not team:
        return None

    return {
        "id": team.get("id"),
        "name": team.get("name") or "TBD",
        "acronym": team.get("acronym") or "",
        "image_url": team.get("image_url") or "",
        "location": team.get("location") or "",
    }


def normalize_result(results, index):
    if not results or len(results) <= index:
        return 0
    return results[index].get("score") or 0


async def live_matches(request):
    url = "https://api.pandascore.co/lives?page=1&per_page=50"

    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {settings.PANDASCORE_TOKEN}",
    }

    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            data = response.json()
    except httpx.HTTPStatusError as error:
        return JsonResponse({
            "matches": [],
            "error": f"PandaScore HTTP error: {error.response.status_code}",
            "details": error.response.text,
        }, status=502)
    except Exception as error:
        return JsonResponse({
            "matches": [],
            "error": str(error),
        }, status=502)

    matches = []

    if isinstance(data, list):
        for item in data:
            match = item.get("match") or {}
            endpoints = item.get("endpoints") or []

            selected_endpoint = None

            for endpoint in endpoints:
                if endpoint.get("type") == "frames" and endpoint.get("open") is True:
                    selected_endpoint = endpoint
                    break

            if selected_endpoint is None:
                for endpoint in endpoints:
                    if endpoint.get("open") is True:
                        selected_endpoint = endpoint
                        break

            opponents = match.get("opponents") or []
            team_1 = normalize_team(opponents[0]) if len(opponents) > 0 else None
            team_2 = normalize_team(opponents[1]) if len(opponents) > 1 else None

            results = match.get("results") or []
            league = match.get("league") or {}
            serie = match.get("serie") or {}
            tournament = match.get("tournament") or {}
            videogame = match.get("videogame") or {}
            winner = match.get("winner") or {}

            streams = match.get("streams_list") or []

            matches.append({
                "id": match.get("id"),
                "name": match.get("name") or "Матч без названия",
                "slug": match.get("slug") or "",
                "status": match.get("status") or "unknown",
                "begin_at": match.get("begin_at"),
                "end_at": match.get("end_at"),
                "scheduled_at": match.get("scheduled_at"),
                "number_of_games": match.get("number_of_games") or match.get("serie", {}).get("full_name") or None,

                "videogame": {
                    "id": videogame.get("id"),
                    "name": videogame.get("name") or "Unknown game",
                    "slug": videogame.get("slug") or "",
                },

                "league": {
                    "id": league.get("id"),
                    "name": league.get("name") or "Unknown league",
                    "image_url": league.get("image_url") or "",
                    "url": league.get("url") or "",
                },

                "serie": {
                    "id": serie.get("id"),
                    "name": serie.get("name") or "",
                    "full_name": serie.get("full_name") or "",
                    "year": serie.get("year") or "",
                    "begin_at": serie.get("begin_at"),
                    "end_at": serie.get("end_at"),
                },

                "tournament": {
                    "id": tournament.get("id"),
                    "name": tournament.get("name") or "Unknown tournament",
                    "slug": tournament.get("slug") or "",
                    "begin_at": tournament.get("begin_at"),
                    "end_at": tournament.get("end_at"),
                },

                "team_1": team_1,
                "team_2": team_2,
                "score_1": normalize_result(results, 0),
                "score_2": normalize_result(results, 1),

                "winner": {
                    "id": winner.get("id"),
                    "name": winner.get("name") or "",
                    "image_url": winner.get("image_url") or "",
                } if winner else None,

                "stream_url": pick_first_url(streams),
                "streams_count": len(streams),
                "endpoint_type": selected_endpoint.get("type") if selected_endpoint else None,
                "endpoint_url": selected_endpoint.get("url") if selected_endpoint else None,
                "endpoints_count": len(endpoints),
                "live_open": bool(selected_endpoint),
            })

    return JsonResponse({
        "matches": matches,
        "count": len(matches),
    })


def matches_api(request):
    matches = Match.objects.select_related(
        "tournament",
        "team_1",
        "team_2",
        "winner"
    ).order_by("-starts_at")[:100]

    data = []

    for match in matches:
        data.append({
            "id": match.id,
            "external_id": match.external_id,
            "status": match.status,
            "score_1": match.score_1,
            "score_2": match.score_2,
            "best_of": match.best_of,
            "starts_at": match.starts_at.isoformat() if match.starts_at else None,
            "finished_at": match.finished_at.isoformat() if match.finished_at else None,
            "stream_url": match.stream_url,

            "tournament": {
                "id": match.tournament.id,
                "external_id": match.tournament.external_id,
                "name": match.tournament.name,
                "game": match.tournament.game,
                "image_url": match.tournament.image_url,
            } if match.tournament else None,

            "team_1": {
                "id": match.team_1.id,
                "external_id": match.team_1.external_id,
                "name": match.team_1.name,
                "acronym": match.team_1.acronym,
                "image_url": match.team_1.image_url,
            } if match.team_1 else None,

            "team_2": {
                "id": match.team_2.id,
                "external_id": match.team_2.external_id,
                "name": match.team_2.name,
                "acronym": match.team_2.acronym,
                "image_url": match.team_2.image_url,
            } if match.team_2 else None,

            "winner": {
                "id": match.winner.id,
                "external_id": match.winner.external_id,
                "name": match.winner.name,
            } if match.winner else None,
        })

    return JsonResponse(data, safe=False)


def matches_page(request):
    return render(request, 'matches.html')