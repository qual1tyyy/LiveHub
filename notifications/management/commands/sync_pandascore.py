from django.core.management.base import BaseCommand
from django.utils.dateparse import parse_datetime
from esports.models import Tournament, Team, Match
from notifications.pandascore_client import PandaScoreClient


class Command(BaseCommand):
    help = "Sync CS2 matches from PandaScore"

    def handle(self, *args, **options):
        client = PandaScoreClient()

        matches = []

        matches += client.get_upcoming_matches()
        matches += client.get_running_matches()
        matches += client.get_past_matches()

        synced_count = 0

        for item in matches:
            tournament_data = item.get("tournament") or {}
            league_data = item.get("league") or {}
            serie_data = item.get("serie") or {}

            if not tournament_data.get("id"):
                continue

            tournament_name = tournament_data.get("name") or item.get("league", {}).get("name") or "Unknown tournament"

            tournament, _ = Tournament.objects.update_or_create(
                external_id=tournament_data["id"],
                defaults={
                    "name": tournament_name,
                    "slug": tournament_data.get("slug") or "",
                    "game": "csgo",
                    "tier": league_data.get("name") or "",
                    "prize_pool": "",
                    "start_date": parse_datetime(tournament_data.get("begin_at")) if tournament_data.get("begin_at") else None,
                    "end_date": parse_datetime(tournament_data.get("end_at")) if tournament_data.get("end_at") else None,
                    "image_url": league_data.get("image_url") or "",
                }
            )

            opponents = item.get("opponents") or []

            team_1 = None
            team_2 = None

            if len(opponents) > 0:
                team_1 = self.get_or_create_team(opponents[0])

            if len(opponents) > 1:
                team_2 = self.get_or_create_team(opponents[1])

            winner = None
            winner_data = item.get("winner")

            if winner_data and winner_data.get("id"):
                winner = Team.objects.filter(external_id=winner_data["id"]).first()

            results = item.get("results") or []

            score_1 = 0
            score_2 = 0

            if len(results) > 0:
                score_1 = results[0].get("score") or 0

            if len(results) > 1:
                score_2 = results[1].get("score") or 0

            status = item.get("status") or "not_started"

            if status not in ["not_started", "running", "finished", "cancelled"]:
                status = "not_started"

            Match.objects.update_or_create(
                external_id=item["id"],
                defaults={
                    "tournament": tournament,
                    "team_1": team_1,
                    "team_2": team_2,
                    "status": status,
                    "score_1": score_1,
                    "score_2": score_2,
                    "winner": winner,
                    "best_of": item.get("number_of_games") or 3,
                    "starts_at": parse_datetime(item.get("begin_at")) if item.get("begin_at") else None,
                    "finished_at": parse_datetime(item.get("end_at")) if item.get("end_at") else None,
                    "stream_url": self.get_stream_url(item),
                }
            )

            synced_count += 1

        self.stdout.write(
            self.style.SUCCESS(f"Synced {synced_count} matches from PandaScore")
        )

    def get_or_create_team(self, opponent_item):
        team_data = opponent_item.get("opponent") or {}

        if not team_data.get("id"):
            return None

        team, _ = Team.objects.update_or_create(
            external_id=team_data["id"],
            defaults={
                "name": team_data.get("name") or "Unknown team",
                "acronym": team_data.get("acronym") or "",
                "image_url": team_data.get("image_url") or "",
                "location": team_data.get("location") or "",
            }
        )

        return team

    def get_stream_url(self, item):
        streams = item.get("streams_list") or []

        if not streams:
            return ""

        first_stream = streams[0] or {}
        return first_stream.get("raw_url") or first_stream.get("embed_url") or ""