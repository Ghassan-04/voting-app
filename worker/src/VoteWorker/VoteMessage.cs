using System.Text.Json;
using System.Text.Json.Serialization;

namespace VoteWorker;

/// <summary>
/// The JSON message the Flask vote service puts on the Redis queue:
/// {"vote_id": "&lt;uuid&gt;", "option": "a" | "b", "cast_at": "&lt;ISO-8601&gt;"}
/// </summary>
public sealed class VoteMessage
{
    public static readonly IReadOnlySet<string> ValidOptions = new HashSet<string> { "a", "b" };

    [JsonPropertyName("vote_id")]
    public Guid VoteId { get; set; }

    [JsonPropertyName("option")]
    public string? Option { get; set; }

    [JsonPropertyName("cast_at")]
    public DateTimeOffset CastAt { get; set; }

    /// <summary>Parses and validates a raw queue payload. Never throws.</summary>
    public static bool TryParse(string raw, out VoteMessage? message, out string error)
    {
        message = null;
        try
        {
            var parsed = JsonSerializer.Deserialize<VoteMessage>(raw);
            if (parsed is null) { error = "payload is JSON null"; return false; }
            if (parsed.VoteId == Guid.Empty) { error = "vote_id is missing or empty"; return false; }
            if (parsed.Option is null || !ValidOptions.Contains(parsed.Option))
            {
                error = $"option must be one of {string.Join(", ", ValidOptions)}";
                return false;
            }
            if (parsed.CastAt == default) { error = "cast_at is missing"; return false; }

            message = parsed;
            error = string.Empty;
            return true;
        }
        catch (JsonException ex)
        {
            error = $"invalid JSON: {ex.Message}";
            return false;
        }
    }
}
