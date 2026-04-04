from anime_data_platform.transforms.myanimelist import (
    build_data_science_features,
    build_marketing_mart,
    flatten_anime_details,
)


def test_flatten_and_gold_frames() -> None:
    records = [
        {
            "id": 1,
            "title": "Cowboy Bebop",
            "alternative_titles": {"en": "Cowboy Bebop", "ja": "カウボーイビバップ"},
            "start_date": "1998-04-03",
            "end_date": "1999-04-24",
            "synopsis": "Space western.",
            "background": "A classic title.",
            "mean": 8.75,
            "rank": 42,
            "popularity": 55,
            "num_list_users": 500000,
            "num_scoring_users": 250000,
            "nsfw": "white",
            "created_at": "2020-01-01T00:00:00+00:00",
            "updated_at": "2020-01-02T00:00:00+00:00",
            "media_type": "tv",
            "status": "finished_airing",
            "genres": [{"id": 1, "name": "Action"}],
            "num_episodes": 26,
            "start_season": {"season": "spring", "year": 1998},
            "broadcast": {"day_of_the_week": "friday", "start_time": "18:00"},
            "source": "original",
            "average_episode_duration": 1440,
            "rating": "r",
            "main_picture": {"medium": "m", "large": "l"},
            "pictures": [{"medium": "m2", "large": "l2"}],
            "studios": [{"id": 14, "name": "Sunrise"}],
            "statistics": {
                "status": {
                    "watching": 10000,
                    "completed": 20000,
                    "on_hold": 500,
                    "dropped": 250,
                    "plan_to_watch": 15000,
                }
            },
            "recommendations": [
                {"node": {"id": 2, "title": "Samurai Champloo"}, "num_recommendations": 99}
            ],
            "related_anime": [
                {
                    "node": {"id": 3, "title": "Cowboy Bebop: Tengoku no Tobira"},
                    "relation_type": "sequel",
                    "relation_type_formatted": "Sequel",
                }
            ],
        }
    ]

    silver_frames = flatten_anime_details(records)

    assert silver_frames["anime"].shape[0] == 1
    assert silver_frames["anime_genres"].shape[0] == 1
    assert silver_frames["anime_studios"].shape[0] == 1
    assert silver_frames["anime_pictures"].shape[0] == 1
    assert silver_frames["anime_recommendations"].shape[0] == 1
    assert silver_frames["anime_related"].shape[0] == 1

    marketing_frame = build_marketing_mart(silver_frames["anime"])
    data_science_frame = build_data_science_features(silver_frames["anime"])

    assert "score_band" in marketing_frame.columns
    assert "popularity_tier" in marketing_frame.columns
    assert "watching_users" in marketing_frame.columns
    assert "title_length" in data_science_frame.columns
    assert int(data_science_frame.iloc[0]["is_finished_airing"]) == 1
