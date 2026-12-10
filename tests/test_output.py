"""
Tests for output formatting functions.
"""

from io import StringIO
from unittest.mock import patch
import pytest
from cclimits import print_section, print_oneline, get_status_icon


class TestPrintSection:
    """Tests for print_section() function."""

    def test_claude_data_basic(self, capsys):
        """Test printing Claude basic usage data."""
        data = {
            "status": "ok",
            "five_hour": {
                "used": "45.5%",
                "remaining": "54.5%",
                "resets_in": "2h 30m"
            },
            "seven_day": {
                "used": "72.3%",
                "remaining": "27.7%",
                "resets_in": "5d 12h"
            }
        }

        print_section("Claude Code", data)
        captured = capsys.readouterr()

        assert "Claude Code" in captured.out
        assert "5-Hour Window" in captured.out
        assert "45.5%" in captured.out
        assert "2h 30m" in captured.out
        assert "7-Day Window" in captured.out
        assert "72.3%" in captured.out

    def test_claude_data_with_opus(self, capsys):
        """Test printing Claude data with Opus usage."""
        data = {
            "status": "ok",
            "five_hour": {
                "used": "30.0%",
                "remaining": "70.0%",
                "resets_in": "1h 15m"
            },
            "opus": {
                "used": "85.0%"
            }
        }

        print_section("Claude Code", data)
        captured = capsys.readouterr()

        assert "Opus (7-day): 85.0% used" in captured.out

    def test_codex_data(self, capsys):
        """Test printing Codex/ChatGPT usage data."""
        data = {
            "auth": "OAuth (ChatGPT)",
            "status": "ok",
            "plan": "Plus",
            "primary_window": {
                "used": "35.0%",
                "remaining": "65.0%",
                "window": "5h",
                "resets_in": "2h 0m"
            },
            "secondary_window": {
                "used": "68.5%",
                "remaining": "31.5%",
                "window": "7d",
                "resets_in": "4d 0h"
            },
            "code_review": {
                "used": "15.0%"
            }
        }

        print_section("OpenAI Codex", data)
        captured = capsys.readouterr()

        assert "Auth: OAuth (ChatGPT)" in captured.out
        assert "Plan: Plus" in captured.out
        assert "5h Window" in captured.out
        assert "7d Window" in captured.out
        assert "Code Review Quota: 15.0% used" in captured.out

    def test_codex_limit_reached(self, capsys):
        """Test Codex data when limit is reached."""
        data = {
            "auth": "OAuth (ChatGPT)",
            "status": "ok",
            "primary_window": {
                "used": "100.0%",
                "remaining": "0.0%",
                "window": "5h"
            },
            "limit_reached": True
        }

        print_section("OpenAI Codex", data)
        captured = capsys.readouterr()

        assert "Rate limit reached" in captured.out
        assert "100.0%" in captured.out

    def test_gemini_data(self, capsys):
        """Test printing Gemini usage data."""
        data = {
            "auth": "OAuth (Google Account)",
            "status": "ok",
            "tier": "Free",
            "models": {
                "gemini-2.5-flash": {
                    "used": "35.0%",
                    "remaining": "65.0%",
                    "resets_in": "12h 30m"
                },
                "gemini-2.5-pro": {
                    "used": "60.0%",
                    "remaining": "40.0%"
                }
            }
        }

        print_section("Gemini CLI", data)
        captured = capsys.readouterr()

        assert "Auth: OAuth (Google Account)" in captured.out
        assert "Tier: Free" in captured.out
        assert "Model Quotas" in captured.out
        assert "gemini-2.5-flash" in captured.out
        assert "35.0% used" in captured.out

    def test_gemini_token_refreshed(self, capsys):
        """Test Gemini data with auto-refreshed token."""
        data = {
            "auth": "OAuth (Google Account)",
            "status": "ok",
            "token_refreshed": True,
            "token_expires_in": "1h 30m",
            "models": {}
        }

        print_section("Gemini CLI", data)
        captured = capsys.readouterr()

        assert "Token auto-refreshed" in captured.out
        assert "Token expires in: 1h 30m" in captured.out

    def test_zai_data(self, capsys):
        """Test printing Z.AI usage data."""
        data = {
            "status": "ok",
            "token_quota": {
                "limit": 10000000,
                "used": 3500000,
                "remaining": 6500000,
                "percentage": 35.0,
                "resets_in": "2d 5h"
            },
            "mcp_quota": {
                "limit": 1000,
                "used": 250,
                "remaining": 750,
                "resets_in": "6d 3h",
                "tools": {"search-prime": 200, "web-reader": 50}
            },
            "weekly_usage": {
                "calls": 1523,
                "tokens": 4500000
            },
            "quota_rate": {"peak": True, "multiplier": "3x", "changes_in": "1h 5m"}
        }

        print_section("Z.AI (GLM-4)", data)
        captured = capsys.readouterr()

        assert "Token Quota:" in captured.out
        assert "35.0%" in captured.out
        assert "3,500,000 / 10,000,000" in captured.out
        assert "MCP Tools (monthly):" in captured.out
        assert "search-prime: 200" in captured.out
        assert "⚡ 3x peak — ends in 1h 5m" in captured.out
        assert "7-Day Historical" in captured.out

    def test_antigravity_model_table(self, capsys):
        """Test printing Antigravity per-model quota table."""
        data = {
            "status": "ok",
            "project_id": "test-project",
            "subscription_tier": "free",
            "summary": {
                "model_count": 2,
                "min_remaining_pct": 65,
                "avg_remaining_pct": 78,
            },
            "models": [
                {"name": "gemini-3-pro", "remaining_pct": 92, "reset_time": "2026-05-30T18:00:00Z"},
                {"name": "claude-opus-4-5-thinking", "remaining_pct": 65, "reset_time": "2026-05-30T17:00:00Z"},
            ],
        }

        print_section("Google Antigravity", data)
        captured = capsys.readouterr()

        assert "Google Antigravity" in captured.out
        assert "Project: test-project" in captured.out
        assert "Tightest:  65% remaining" in captured.out
        assert captured.out.index("claude-opus-4-5-thinking") < captured.out.index("gemini-3-pro")

    def test_antigravity_grouped_and_unknown_window_refresh_labels(self, capsys):
        """Detailed Antigravity view distinguishes 5h refresh, weekly reset, and unknown-window per-model timing."""
        data = {
            "status": "ok",
            "project_id": "test-project",
            "subscription_tier": "free-tier",
            "quota_groups": [
                {
                    "name": "Gemini Models",
                    "short_name": "Gemini",
                    "description": "Gemini Flash, Gemini Pro",
                    "buckets": {
                        "5h": {"used_pct": 12.2, "remaining_pct": 87.8, "resets_in": "1h 42m"},
                        "weekly": {"used_pct": 2.2, "remaining_pct": 97.8, "resets_in": "4d 5h"},
                    },
                },
                {
                    "name": "Experimental Pool",
                    "short_name": "EP",
                    "buckets": {
                        "unknown": {"used_pct": 15.0, "remaining_pct": 85.0, "resets_in": "2h 10m"},
                    },
                },
            ],
            "summary": {
                "model_count": 2,
                "min_remaining_pct": 85,
                "avg_remaining_pct": 88,
                "next_reset_in": "1h 42m",
            },
            "models": [
                {"name": "gemini-3-pro", "remaining_pct": 85, "reset_time": "2099-01-01T03:00:00Z"},
            ],
        }

        print_section("Google Antigravity", data)
        out = capsys.readouterr().out

        assert "5h: 12.2% used / 87.8% remaining (refreshes in 1h 42m)" in out
        assert "weekly: 2.2% used / 97.8% remaining (resets in 4d 5h)" in out
        assert "quota (window unknown): 15% used / 85% remaining (refreshes in 2h 10m)" in out
        assert "Earliest refresh: 1h 42m (per-model, window unknown)" in out
        assert "Next Refresh" in out

    def test_synthetic_detailed_regeneration_and_legacy_subscription(self, capsys):
        """Detailed Synthetic view shows percent used, incremental regen, and neutral subscription label."""
        data = {
            "status": "ok",
            "subscription": {
                "limit": 500,
                "used": 0,
                "remaining": 500,
                "percentage": 0,
                "resets_in": "3h 4m",
            },
            "weekly_credits": {
                "percent_remaining": 55,
                "percent_used": 45,
                "next_regen_percent": 2,
                "next_regen_in": "22m",
            },
        }

        print_section("Synthetic.new", data)
        out = capsys.readouterr().out

        assert "Subscription:" in out
        assert "Daily" not in out
        assert "Used:       45%" in out
        assert "Remaining:  55%" in out
        assert "Next regen: +2% in 22m (capped at 100%)" in out

    def test_synthetic_detailed_legacy_credits_and_missing_timing(self, capsys):
        """Detailed Synthetic view handles legacy credit strings and missing regen timing."""
        legacy = {
            "status": "ok",
            "weekly_credits": {
                "percent_remaining": 80,
                "percent_used": 20,
                "max_credits": "$72.00",
                "remaining_credits": "$57.60",
                "next_regen_credits": "$1.44",
                "next_regen_in": "2h 53m",
            },
        }
        print_section("Synthetic.new", legacy)
        out_legacy = capsys.readouterr().out
        assert "Remaining:  $57.60 / $72.00 (80%)" in out_legacy
        assert "Next regen: +$1.44 in 2h 53m" in out_legacy

        no_timing = {
            "status": "ok",
            "weekly_credits": {"percent_remaining": 100, "percent_used": 0},
        }
        print_section("Synthetic.new", no_timing)
        out_no_timing = capsys.readouterr().out
        assert "Used:       0%" in out_no_timing
        assert "Next regen:" not in out_no_timing

    def test_error_message(self, capsys):
        """Test printing error message."""
        data = {
            "error": "Token expired",
            "hint": "Run 'gemini' to refresh token"
        }

        print_section("Test Tool", data)
        captured = capsys.readouterr()

        assert "Token expired" in captured.out
        assert "Run 'gemini' to refresh token" in captured.out

    def test_authenticated_status(self, capsys):
        """Test printing authenticated status."""
        data = {
            "status": "authenticated",
            "auth": "API Key",
            "api_key_valid": True
        }

        print_section("Test Tool", data)
        captured = capsys.readouterr()

        assert "Authenticated" in captured.out
        assert "Auth: API Key" in captured.out
        assert "API Key: valid" in captured.out

    def test_minimal_data(self, capsys):
        """Test printing minimal data."""
        data = {
            "status": "ok",
            "note": "No detailed quota available"
        }

        print_section("Test Tool", data)
        captured = capsys.readouterr()

        assert "Test Tool" in captured.out
        assert "Connected" in captured.out
        assert "No detailed quota available" in captured.out

    def test_dashboard_link(self, capsys):
        """Test printing dashboard link."""
        data = {
            "status": "authenticated",
            "dashboard": "https://example.com/dashboard"
        }

        print_section("Test Tool", data)
        captured = capsys.readouterr()

        assert "https://example.com/dashboard" in captured.out

    def test_hint_and_fallback(self, capsys):
        """Test printing hint and fallback messages."""
        data = {
            "hint": "Check usage at platform.example.com",
            "fallback": "https://platform.example.com/usage"
        }

        print_section("Test Tool", data)
        captured = capsys.readouterr()

        assert "Check usage at platform.example.com" in captured.out
        assert "https://platform.example.com/usage" in captured.out


class TestPrintOneline:
    """Tests for print_oneline() function."""

    def test_single_tool_5h_window(self, capsys):
        """Test single tool with 5h window."""
        results = {
            "claude": {
                "status": "ok",
                "five_hour": {"used": "45.5%"},
                "seven_day": {"used": "72.3%"}
            }
        }

        print_oneline(results, "5h")
        captured = capsys.readouterr()

        assert "Claude: 45.5% (5h)" in captured.out
        assert "✅" in captured.out or "⚠️" in captured.out  # Icon depends on percentage

    def test_single_tool_7d_window(self, capsys):
        """Test single tool with 7d window."""
        results = {
            "claude": {
                "status": "ok",
                "five_hour": {"used": "45.5%"},
                "seven_day": {"used": "72.3%"}
            }
        }

        print_oneline(results, "7d")
        captured = capsys.readouterr()

        assert "Claude: 72.3% (7d)" in captured.out

    def test_multiple_tools(self, capsys):
        """Test multiple tools in one line."""
        results = {
            "claude": {
                "status": "ok",
                "five_hour": {"used": "45.5%"},
                "seven_day": {"used": "72.3%"}
            },
            "codex": {
                "status": "ok",
                "primary_window": {"used": "35.0%"},
                "secondary_window": {"used": "68.5%"}
            }
        }

        print_oneline(results, "5h")
        captured = capsys.readouterr()

        assert "Claude: 45.5% (5h)" in captured.out
        assert "Codex: 35.0% (5h)" in captured.out
        assert " | " in captured.out  # Separator

    def test_error_states(self, capsys):
        """Test tools with errors."""
        results = {
            "claude": {"error": "No credentials"},
            "codex": {"error": "Token expired"}
        }

        print_oneline(results, "5h")
        captured = capsys.readouterr()

        assert "Claude: ❌" in captured.out
        assert "Codex: ⏰" in captured.out

    def test_zai_in_oneline(self, capsys):
        """Test Z.AI in oneline output."""
        results = {
            "zai": {
                "status": "ok",
                "token_quota": {"percentage": 35.0}
            }
        }

        print_oneline(results, "5h")
        captured = capsys.readouterr()

        assert "Z.AI: 35.0%" in captured.out
        assert "✅" in captured.out

    def test_gemini_in_oneline(self, capsys):
        """Test Gemini in oneline output (grouped by tier)."""
        results = {
            "gemini": {
                "status": "ok",
                "models": {
                    "gemini-2.5-flash": {"used": "35.0%"},
                    "gemini-2.5-pro": {"used": "60.0%"},
                    "gemini-3-flash-preview": {"used": "20.0%"}
                }
            }
        }

        print_oneline(results, "5h")
        captured = capsys.readouterr()

        assert "Gemini:" in captured.out
        assert "3-Flash 20.0%" in captured.out
        assert "Flash 35.0%" in captured.out
        assert "Pro 60.0%" in captured.out

    def test_antigravity_in_oneline_shows_usage(self, capsys):
        """Test Antigravity oneline output displays usage, not remaining quota."""
        results = {
            "antigravity": {
                "status": "ok",
                "summary": {
                    "model_count": 20,
                    "min_remaining_pct": 96,
                    "avg_remaining_pct": 99,
                },
            }
        }

        print_oneline(results, "5h")
        captured = capsys.readouterr()

        assert "Antigravity: 4% (20 models)" in captured.out
        assert "96%" not in captured.out

    def test_high_usage_icons(self, capsys):
        """Test status icons for high usage."""
        results = {
            "claude": {
                "status": "ok",
                "five_hour": {"used": "95.0%"}  # High usage
            }
        }

        print_oneline(results, "5h")
        captured = capsys.readouterr()

        assert "Claude: 95.0% (5h)" in captured.out
        assert "🔴" in captured.out  # Red for 90%+

    def test_warning_usage_icons(self, capsys):
        """Test status icons for warning usage."""
        results = {
            "claude": {
                "status": "ok",
                "five_hour": {"used": "75.0%"}  # Warning usage
            }
        }

        print_oneline(results, "5h")
        captured = capsys.readouterr()

        assert "Claude: 75.0% (5h)" in captured.out
        assert "⚠️" in captured.out  # Warning for 70%+

    def test_all_four_tools(self, capsys):
        """Test all four tools in oneline output."""
        results = {
            "claude": {
                "status": "ok",
                "five_hour": {"used": "45.5%"},
                "seven_day": {"used": "72.3%"}
            },
            "codex": {
                "status": "ok",
                "primary_window": {"used": "35.0%"},
                "secondary_window": {"used": "68.5%"}
            },
            "zai": {
                "status": "ok",
                "token_quota": {"percentage": 30.0}
            },
            "gemini": {
                "status": "ok",
                "models": {
                    "gemini-2.5-flash": {"used": "25.0%"},
                    "gemini-2.5-pro": {"used": "50.0%"}
                }
            }
        }

        print_oneline(results, "5h")
        captured = capsys.readouterr()

        # Check all tools are present
        assert "Claude:" in captured.out
        assert "Codex:" in captured.out
        assert "Z.AI:" in captured.out
        assert "Gemini:" in captured.out
        # Check separators
        assert captured.out.count(" | ") >= 3

    def test_default_window(self, capsys):
        """Test default window (5h) when not specified."""
        results = {
            "claude": {
                "status": "ok",
                "five_hour": {"used": "45.5%"},
                "seven_day": {"used": "72.3%"}
            }
        }

        print_oneline(results)  # No window specified
        captured = capsys.readouterr()

        assert "Claude: 45.5% (5h)" in captured.out

    def test_invalid_window_defaults_to_5h(self, capsys):
        """Test invalid window defaults to 5h."""
        results = {
            "claude": {
                "status": "ok",
                "five_hour": {"used": "45.5%"},
                "seven_day": {"used": "72.3%"}
            }
        }

        print_oneline(results, "invalid")
        captured = capsys.readouterr()

        # Should use 5h as fallback
        assert "Claude: 45.5% (5h)" in captured.out

    def test_gemini_partial_tier_data(self, capsys):
        """Test Gemini with only some tiers having data."""
        results = {
            "gemini": {
                "status": "ok",
                "models": {
                    "gemini-2.5-flash": {"used": "35.0%"},
                    "gemini-2.5-pro": {"used": "60.0%"}
                    # Missing 3-Flash tier
                }
            }
        }

        print_oneline(results, "5h")
        captured = capsys.readouterr()

        assert "Flash 35.0%" in captured.out
        assert "Pro 60.0%" in captured.out
        # 3-Flash should not appear
        assert "3-Flash" not in captured.out


class TestPrintOnelineEdgeCases:
    """Edge case tests for oneline output."""

    def test_empty_results(self, capsys):
        """Test oneline with empty results."""
        print_oneline({})
        captured = capsys.readouterr()
        # Should just print newline
        assert captured.out == "\n"

    def test_invalid_window_uses_5h_fallback(self, capsys):
        """Test invalid window values use the 5h fallback."""
        results = {
            "claude": {
                "status": "ok",
                "five_hour": {"used": "45.5%"},
                "seven_day": {"used": "72.3%"}
            }
        }
        print_oneline(results, "invalid")
        captured = capsys.readouterr()
        assert "Claude: 45.5% (5h)" in captured.out


class TestOnelineSingleWindowDegradation:
    """A provider that exposes only one window still renders in every mode,
    labeled by the window it actually has (Codex weekly-only case)."""

    def test_both_mode_shows_lone_weekly_window(self, capsys):
        results = {"codex": {"status": "ok", "secondary_window": {"used": "6%"}}}
        print_oneline(results, "both")
        captured = capsys.readouterr()
        assert "Codex: 6% (7d)" in captured.out

    def test_5h_mode_falls_back_to_weekly(self, capsys):
        results = {"codex": {"status": "ok", "secondary_window": {"used": "6%"}}}
        print_oneline(results, "5h")
        captured = capsys.readouterr()
        assert "Codex: 6% (7d)" in captured.out

    def test_both_mode_still_dual_when_both_present(self, capsys):
        results = {"codex": {"status": "ok",
                             "primary_window": {"used": "35%"},
                             "secondary_window": {"used": "68%"}}}
        print_oneline(results, "both")
        captured = capsys.readouterr()
        assert "Codex: 35%/68%" in captured.out


class TestOnelineMissingCredentials:
    """Missing credentials render 🔑 (config issue), not ❌ (outage)."""

    def test_no_creds_shows_key_icon(self, capsys):
        results = {
            "zai": {"error": "No credentials found"},
            "codex": {"error": "Token expired"},
        }
        print_oneline(results, "both")
        captured = capsys.readouterr()
        assert "Z.AI: 🔑" in captured.out
        assert "Codex: ⏰" in captured.out

    def test_no_creds_noemoji_shows_no_key_text(self, capsys):
        results = {"zai": {"error": "No credentials found"}}
        print_oneline(results, "5h", use_color=True)
        captured = capsys.readouterr()
        assert "no key" in captured.out
        assert "ERR" not in captured.out


class TestOnelineResets:
    """--resets appends compact reset countdowns to oneline output."""

    def test_default_omits_resets(self, capsys):
        results = {"claude": {"status": "ok",
                              "five_hour": {"used": "45.5%", "resets_in": "2h 15m"},
                              "seven_day": {"used": "72.3%", "resets_in": "4d 12h"}}}
        print_oneline(results, "5h")
        assert "↻" not in capsys.readouterr().out

    def test_single_window_reset(self, capsys):
        results = {"claude": {"status": "ok",
                              "five_hour": {"used": "45.5%", "resets_in": "2h 15m"},
                              "seven_day": {"used": "72.3%", "resets_in": "4d 12h"}}}
        print_oneline(results, "5h", show_resets=True)
        assert "↻2h15m" in capsys.readouterr().out

    def test_both_windows_reset(self, capsys):
        results = {"claude": {"status": "ok",
                              "five_hour": {"used": "45.5%", "resets_in": "2h 15m"},
                              "seven_day": {"used": "72.3%", "resets_in": "4d 12h"}}}
        print_oneline(results, "both", show_resets=True)
        assert "↻2h15m/4d12h" in capsys.readouterr().out

    def test_missing_or_na_reset_omitted(self, capsys):
        results = {"claude": {"status": "ok",
                              "five_hour": {"used": "45.5%", "resets_in": "N/A"}},
                   "zai": {"status": "ok", "token_quota": {"percentage": 30.0}}}
        print_oneline(results, "5h", show_resets=True)
        assert "↻" not in capsys.readouterr().out

    def test_antigravity_earliest_reset(self, capsys):
        results = {"antigravity": {"status": "ok",
                                   "summary": {"min_remaining_pct": 97, "model_count": 20,
                                               "next_reset_in": "1h 30m"}}}
        print_oneline(results, "5h", show_resets=True)
        assert "Antigravity: 3% (20 models) ✅ ↻1h30m" in capsys.readouterr().out

    def test_antigravity_grouped_oneline_both(self, capsys):
        """quota_groups render as paired 5h/weekly used percentages per model family."""
        results = {"antigravity": {"status": "ok",
                                    "quota_groups": [
                                        {"name": "Gemini Models", "short_name": "Gemini",
                                         "buckets": {"5h": {"used_pct": 0.1, "remaining_pct": 99.9, "resets_in": "4h 50m"},
                                                     "weekly": {"used_pct": 0.8, "remaining_pct": 99.2, "resets_in": "13h 0m"}}},
                                        {"name": "Claude and GPT models", "short_name": "Claude/GPT",
                                         "buckets": {"5h": {"used_pct": 0.0, "remaining_pct": 100.0, "resets_in": "4h 59m"},
                                                     "weekly": {"used_pct": 78.2, "remaining_pct": 21.8, "resets_in": "13h 0m"}}},
                                    ]}}
        print_oneline(results, "both", show_resets=True)
        out = capsys.readouterr().out
        assert "Antigravity Gemini: 0.1%/0.8% ✅ ↻4h50m/13h0m" in out
        assert "Antigravity Claude/GPT: 0%/78.2% ⚠️ ↻4h59m/13h0m" in out
        # 78.2% is used quota, not remaining headroom
        assert "Antigravity: 78%" not in out

    def test_antigravity_grouped_oneline_single_window(self, capsys):
        """window='5h' shows only the 5h bucket, labeled."""
        results = {"antigravity": {"status": "ok",
                                    "quota_groups": [
                                        {"name": "Gemini Models", "short_name": "Gemini",
                                         "buckets": {"5h": {"used_pct": 0.1, "remaining_pct": 99.9, "resets_in": "4h 50m"},
                                                     "weekly": {"used_pct": 0.8, "remaining_pct": 99.2, "resets_in": "13h 0m"}}},
                                    ]}}
        print_oneline(results, "5h", show_resets=True)
        out = capsys.readouterr().out
        assert "Antigravity Gemini: 0.1% (5h) ✅ ↻4h50m" in out
        assert "78" not in out

    def test_zai_and_synthetic_resets(self, capsys):
        results = {
            "zai": {"status": "ok", "token_quota": {"percentage": 30.0, "resets_in": "1h 5m"}},
            "synthetic": {"status": "ok",
                          "rolling_5h": {"percentage": 10, "next_tick_in": "45m"},
                          "weekly_credits": {"percent_used": 20, "next_regen_percent": 2, "next_regen_in": "22m"}},
        }
        print_oneline(results, "both", show_resets=True)
        out = capsys.readouterr().out
        assert "Z.AI" in out and "↻1h5m" in out
        assert "Synthetic: 10%/20% ✅ ↻45m (+2% in 22m)" in out

    def test_zai_both_mode_includes_mcp_reset(self, capsys):
        results = {"zai": {
            "status": "ok",
            "token_quota": {"percentage": 30.0, "resets_in": "1h 5m"},
            "mcp_quota": {"limit": 4000, "used": 1000, "resets_in": "6d 1h"},
        }}
        print_oneline(results, "both", show_resets=True)
        out = capsys.readouterr().out
        assert "Z.AI: 30.0%/25%" in out and "↻1h5m/6d1h" in out


class TestSyntheticAndAntigravityWindowSemantics:
    """Regression tests for Synthetic regeneration semantics and Antigravity known/unknown windows."""

    def test_synthetic_weekly_only_all_windows_and_resets(self, capsys):
        """Weekly-only Synthetic renders 45% (7d) across 5h/7d/both and (+2% in 22m) with --resets."""
        results = {
            "synthetic": {
                "status": "ok",
                "subscription": {"limit": 500, "used": 0, "remaining": 500, "percentage": 0, "resets_in": "3h 4m"},
                "rolling_5h": {"limit": 0, "used": 0, "remaining": 0, "percentage": 0},
                "weekly_credits": {
                    "percent_remaining": 55,
                    "percent_used": 45,
                    "next_regen_percent": 2,
                    "next_regen_in": "22m",
                },
            }
        }
        for win in ("5h", "7d", "both"):
            print_oneline(results, win, show_resets=False)
            out_plain = capsys.readouterr().out.strip()
            assert out_plain == "Synthetic: 45% (7d) ✅"

            print_oneline(results, win, show_resets=True)
            out_resets = capsys.readouterr().out.strip()
            assert out_resets == "Synthetic: 45% (7d) ✅ (+2% in 22m)"
            assert "↻" not in out_resets

        print_oneline(results, "5h", use_color=True, show_resets=True)
        out_color = capsys.readouterr().out.strip()
        assert "(7d) (+2% in 22m)" in out_color

    def test_synthetic_rolling_only_graceful_fallback(self, capsys):
        """Legacy rolling-only Synthetic degrades to (5h) in all window modes."""
        results = {
            "synthetic": {
                "status": "ok",
                "rolling_5h": {"limit": 1500, "used": 225, "remaining": 1275, "percentage": 15, "next_tick_in": "45m"},
            }
        }
        for win in ("5h", "7d", "both"):
            print_oneline(results, win, show_resets=True)
            assert capsys.readouterr().out.strip() == "Synthetic: 15% (5h) ✅ ↻45m"

    def test_synthetic_regen_increment_variants_and_missing_timing(self, capsys):
        """Synthetic uses API-provided increment (%, $ credits, or generic regen) and omits missing/zero timing."""
        # Fractional percent increment
        print_oneline({"synthetic": {"status": "ok", "weekly_credits": {
            "percent_used": 33, "next_regen_percent": 2.5, "next_regen_in": "2h 17m",
        }}}, "7d", show_resets=True)
        assert capsys.readouterr().out.strip() == "Synthetic: 33% (7d) ✅ (+2.5% in 2h17m)"

        # Legacy dollar increment
        print_oneline({"synthetic": {"status": "ok", "weekly_credits": {
            "percent_used": 20, "next_regen_credits": "$1.44", "next_regen_in": "2h 53m",
        }}}, "7d", show_resets=True)
        assert capsys.readouterr().out.strip() == "Synthetic: 20% (7d) ✅ (+$1.44 in 2h53m)"

        # Timing without increment field: describes regen, never claims full reset ↻ or invented +2%
        print_oneline({"synthetic": {"status": "ok", "weekly_credits": {
            "percent_used": 20, "next_regen_in": "3d 2h",
        }}}, "7d", show_resets=True)
        out_no_inc = capsys.readouterr().out.strip()
        assert out_no_inc == "Synthetic: 20% (7d) ✅ (regen in 3d2h)"
        assert "↻" not in out_no_inc

        # Missing timing or zero regen increment omits suffix
        for wc in (
            {"percent_used": 0},
            {"percent_used": 100, "next_regen_percent": 0, "next_regen_in": "22m"},
        ):
            print_oneline({"synthetic": {"status": "ok", "weekly_credits": wc}}, "5h", show_resets=True)
            out_none = capsys.readouterr().out.strip()
            assert "in 22m" not in out_none and "↻" not in out_none

        # Subscription counter alone never masquerades as 5h or 7d quota
        print_oneline({"synthetic": {"status": "ok", "subscription": {
            "limit": 500, "used": 0, "remaining": 500, "percentage": 0,
        }}}, "5h")
        assert capsys.readouterr().out.strip() == ""

    def test_antigravity_known_vs_unknown_window_semantics(self, capsys):
        """Known group buckets show (5h)/(7d); unlabeled groups and per-model fallback stay unknown-window."""
        # Known 7d window selection on grouped buckets
        grouped_known = {"antigravity": {"status": "ok", "quota_groups": [
            {"name": "Gemini Models", "short_name": "Gemini",
             "buckets": {"5h": {"used_pct": 1.0, "remaining_pct": 99.0, "resets_in": "2h 10m"},
                         "weekly": {"used_pct": 14.5, "remaining_pct": 85.5, "resets_in": "5d 3h"}}},
        ]}}
        print_oneline(grouped_known, "7d", show_resets=True)
        assert capsys.readouterr().out.strip() == "Antigravity Gemini: 14.5% (7d) ✅ ↻5d3h"

        # Unlabeled group bucket: no (5h) or (7d) tag invented
        grouped_unknown = {"antigravity": {"status": "ok", "quota_groups": [
            {"name": "Gemini Models", "short_name": "Gemini",
             "buckets": {"unknown": {"used_pct": 12.0, "remaining_pct": 88.0, "resets_in": "1h 42m"}}},
        ]}}
        for win in ("5h", "7d", "both"):
            print_oneline(grouped_unknown, win, show_resets=True)
            out = capsys.readouterr().out.strip()
            assert out == "Antigravity Gemini: 12% ✅ ↻1h42m"
            assert "(5h)" not in out and "(7d)" not in out

        # Per-model fallback (even with free-tier or ultra subscription_tier): stays unknown-window across modes
        fallback = {"antigravity": {
            "status": "ok",
            "subscription_tier": "free-tier",
            "summary": {"model_count": 12, "min_remaining_pct": 80, "avg_remaining_pct": 95, "next_reset_in": "2h 5m"},
        }}
        for win in ("5h", "7d", "both"):
            print_oneline(fallback, win, show_resets=True)
            out = capsys.readouterr().out.strip()
            assert out == "Antigravity: 20% (12 models) ✅ ↻2h5m"
            assert "(5h)" not in out and "(7d)" not in out


class TestOnelineCacheAge:
    """Cached oneline output is labeled with its age."""

    def test_cache_age_suffix(self, capsys):
        results = {"zai": {"status": "ok", "token_quota": {"percentage": 30.0}}}
        print_oneline(results, "5h", cache_age=42)
        captured = capsys.readouterr()
        assert captured.out.rstrip().endswith("(cached 42s)")

    def test_no_suffix_when_live(self, capsys):
        results = {"zai": {"status": "ok", "token_quota": {"percentage": 30.0}}}
        print_oneline(results, "5h")
        captured = capsys.readouterr()
        assert "cached" not in captured.out


class TestZaiOnelineBoth:
    """In 'both' mode Z.AI shows tokens%/MCP-tools% like other dual-window providers."""

    def test_both_shows_mcp_quota(self, capsys):
        results = {"zai": {
            "status": "ok",
            "token_quota": {"percentage": 1},
            "mcp_quota": {"limit": 4000, "used": 1000, "remaining": 3000},
        }}
        print_oneline(results, "both")
        captured = capsys.readouterr()
        assert "Z.AI: 1%/25%" in captured.out

    def test_both_without_mcp_quota_falls_back(self, capsys):
        results = {"zai": {"status": "ok", "token_quota": {"percentage": 30.0}}}
        print_oneline(results, "both")
        captured = capsys.readouterr()
        assert "Z.AI: 30.0% (5h)" in captured.out

    def test_5h_window_unchanged(self, capsys):
        results = {"zai": {
            "status": "ok",
            "token_quota": {"percentage": 30.0},
            "mcp_quota": {"limit": 4000, "used": 1000},
        }}
        print_oneline(results, "5h")
        captured = capsys.readouterr()
        assert "Z.AI: 30.0% (5h)" in captured.out

    def test_peak_marker_in_oneline(self, capsys):
        results = {"zai": {
            "status": "ok",
            "token_quota": {"percentage": 30.0},
            "quota_rate": {"peak": True, "multiplier": "3x", "changes_in": "1h 0m"},
        }}
        print_oneline(results, "5h")
        captured = capsys.readouterr()
        assert "⚡3x" in captured.out

    def test_no_peak_marker_offpeak(self, capsys):
        results = {"zai": {
            "status": "ok",
            "token_quota": {"percentage": 30.0},
            "quota_rate": {"peak": False, "multiplier": "1x (promo)", "changes_in": "5h 0m"},
        }}
        print_oneline(results, "5h")
        captured = capsys.readouterr()
        assert "⚡" not in captured.out.split("Z.AI")[1].split("\n")[0]


class TestOnelineExpiredToken:
    """Expired tokens render ⏰ instead of silently vanishing from the line.

    (Renderer-level contract.  main() drops an expired/no-creds Gemini entry
    before rendering in check-all mode — see TestGeminiSuppression in
    test_cli.py — so this render path is reached via explicit --gemini.)
    """

    def test_gemini_expired_token_shown(self, capsys):
        results = {"gemini": {"token_status": "expired", "hint_refresh": "Run 'gemini' to refresh token"}}
        print_oneline(results, "both")
        captured = capsys.readouterr()
        assert "Gemini: ⏰" in captured.out

    def test_codex_expired_token_shown(self, capsys):
        results = {"codex": {"auth": "OAuth (ChatGPT)", "token_status": "expired"}}
        print_oneline(results, "5h")
        captured = capsys.readouterr()
        assert "Codex: ⏰" in captured.out

    def test_claude_token_expired_error_uses_expired_icon(self, capsys):
        results = {"claude": {"error": "Token expired", "hint": "Run 'claude' to re-authenticate"}}
        print_oneline(results, "5h")
        captured = capsys.readouterr()
        assert "Claude: ⏰" in captured.out

    def test_expired_noemoji(self, capsys):
        results = {"gemini": {"token_status": "expired"}}
        print_oneline(results, "5h", use_color=True)
        captured = capsys.readouterr()
        assert "expired" in captured.out


class TestOnelineStaleFallback:
    """Stale-cache fallback entries render a visible age marker in oneline."""

    def test_stale_marker_shown(self, capsys):
        results = {"zai": {
            "status": "ok",
            "token_quota": {"percentage": 1},
            "stale_fallback": True,
            "stale_age_seconds": 1920,  # 32m
        }}
        print_oneline(results, "5h")
        captured = capsys.readouterr()
        assert "Z.AI: 1% (5h)" in captured.out
        assert "(stale 32m)" in captured.out

    def test_non_stale_no_marker(self, capsys):
        results = {"zai": {
            "status": "ok",
            "token_quota": {"percentage": 1},
        }}
        print_oneline(results, "5h")
        captured = capsys.readouterr()
        assert "stale" not in captured.out

    def test_stale_marker_seconds(self, capsys):
        results = {"zai": {
            "status": "ok",
            "token_quota": {"percentage": 1},
            "stale_fallback": True,
            "stale_age_seconds": 42,
        }}
        print_oneline(results, "5h")
        captured = capsys.readouterr()
        assert "(stale 42s)" in captured.out

    def test_stale_marker_with_color(self, capsys):
        results = {"zai": {
            "status": "ok",
            "token_quota": {"percentage": 1},
            "stale_fallback": True,
            "stale_age_seconds": 300,
        }}
        print_oneline(results, "5h", use_color=True)
        captured = capsys.readouterr()
        assert "(stale 5m)" in captured.out


class TestPrintSectionStaleFallback:
    """Detailed output shows a stale-fallback notice line."""

    def test_stale_line_shown(self, capsys):
        data = {
            "status": "ok",
            "five_hour": {"used": "45.0%"},
            "stale_fallback": True,
            "stale_age_seconds": 1800,
        }
        print_section("Claude Code", data)
        captured = capsys.readouterr()
        assert "Stale fallback" in captured.out
        assert "30m" in captured.out

    def test_non_stale_no_stale_line(self, capsys):
        data = {
            "status": "ok",
            "five_hour": {"used": "45.0%"},
        }
        print_section("Claude Code", data)
        captured = capsys.readouterr()
        assert "Stale fallback" not in captured.out


class TestCopilotOutput:
    """Copilot detailed section + oneline rendering."""

    GOOD = {
        "status": "ok",
        "auth": "$GITHUB_TOKEN",
        "account": "octocat",
        "plan": "individual",
        "premium_requests": {
            "used": 60, "entitlement": 300, "remaining": 240,
            "percentage": 20, "resets_in": "26d 2h", "reset_date": "2099-09-01",
        },
        "unlimited_buckets": ["chat", "completions"],
        "dashboard_url": "https://github.com/settings/copilot/features",
    }

    def test_section_shows_premium_requests(self, capsys):
        print_section("GitHub Copilot", dict(self.GOOD))
        captured = capsys.readouterr()
        assert "Premium Requests (monthly):" in captured.out
        assert "60 / 300 (20%)" in captured.out
        assert "Remaining: 240" in captured.out
        assert "Resets in: 26d 2h (2099-09-01)" in captured.out
        assert "chat, completions: unlimited" in captured.out
        assert "Plan: individual" in captured.out
        assert "Account: octocat" in captured.out

    def test_section_unlimited(self, capsys):
        data = dict(self.GOOD)
        data["premium_requests"] = {"unlimited": True, "resets_in": "26d 2h"}
        print_section("GitHub Copilot", data)
        captured = capsys.readouterr()
        assert "Unlimited" in captured.out

    def test_oneline_percentage(self, capsys):
        print_oneline({"copilot": dict(self.GOOD)})
        captured = capsys.readouterr()
        assert "Copilot: 20% (mo) ✅" in captured.out

    def test_oneline_resets(self, capsys):
        print_oneline({"copilot": dict(self.GOOD)}, show_resets=True)
        captured = capsys.readouterr()
        assert "↻26d2h" in captured.out

    def test_oneline_unlimited(self, capsys):
        data = dict(self.GOOD)
        data["premium_requests"] = {"unlimited": True}
        print_oneline({"copilot": data})
        captured = capsys.readouterr()
        assert "Copilot: ∞ (mo) ✅" in captured.out

    def test_oneline_high_usage_icon(self, capsys):
        data = dict(self.GOOD)
        data["premium_requests"] = {"used": 285, "entitlement": 300,
                                    "remaining": 15, "percentage": 95}
        print_oneline({"copilot": data})
        captured = capsys.readouterr()
        assert "Copilot: 95% (mo) 🔴" in captured.out

    def test_oneline_no_creds_icon(self, capsys):
        print_oneline({"copilot": {"error": "No credentials found"}})
        captured = capsys.readouterr()
        assert "Copilot: 🔑" in captured.out
