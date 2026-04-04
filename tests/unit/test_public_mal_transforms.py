from anime_data_platform.transforms.public_mal import (
    build_public_user_animelist_frame,
    build_public_user_profile_frame,
    flatten_public_animelist_items,
)


def test_public_mal_frames() -> None:
    profile_frame = build_public_user_profile_frame(
        [{"username": "demo", "page_title": "demo profile", "raw_html_length": 1234}]
    )
    animelist_frame = build_public_user_animelist_frame(
        [{"username": "demo", "page_title": "demo list", "raw_html_length": 5678}]
    )

    assert profile_frame.iloc[0]["username"] == "demo"
    assert animelist_frame.iloc[0]["page_title"] == "demo list"


def test_flatten_public_animelist_items() -> None:
    items = [
        {
            "status": 2,
            "score": 8,
            "tags": "favorite",
            "is_rewatching": 0,
            "num_watched_episodes": 26,
            "created_at": 1,
            "updated_at": 2,
            "anime_title": "Cowboy Bebop",
            "anime_title_eng": "Cowboy Bebop",
            "title_localized": None,
            "anime_num_episodes": 26,
            "anime_airing_status": 2,
            "anime_id": 1,
            "anime_studios": [{"id": 14, "name": "Sunrise"}],
            "anime_licensors": [{"id": 100, "name": "Funimation"}],
            "anime_season": {"year": 1998, "season": "Spring"},
            "anime_total_members": 500000,
            "anime_total_scores": 250000,
            "anime_score_val": 8.75,
            "anime_score_diff": -1,
            "anime_popularity": 55,
            "has_episode_video": True,
            "has_promotion_video": False,
            "has_video": True,
            "video_url": "/anime/1/video",
            "genres": [{"id": 1, "name": "Action"}],
            "demographics": [{"id": 27, "name": "Shounen"}],
            "anime_url": "/anime/1/Cowboy_Bebop",
            "anime_image_path": "https://cdn.example/cb.jpg",
            "is_added_to_list": True,
            "anime_media_type_string": "TV",
            "anime_mpaa_rating_string": "R",
            "start_date_string": "2024-01-01",
            "finish_date_string": "2024-01-31",
            "anime_start_date_string": "1998-04-03",
            "anime_end_date_string": "1999-04-24",
            "days_string": "30",
            "storage_string": "",
            "priority_string": "Low",
            "notes": "",
            "editable_notes": "",
        }
    ]
    frames = flatten_public_animelist_items("demo", items)
    assert frames["public_user_animelist_entries"].shape[0] == 1
    assert frames["public_user_animelist_genres"].shape[0] == 1
    assert frames["public_user_animelist_studios"].shape[0] == 1
    assert frames["public_user_animelist_licensors"].shape[0] == 1
    assert frames["public_user_animelist_demographics"].shape[0] == 1
