using VoteWorker;
using Xunit;

namespace VoteWorker.Tests;

public class VoteMessageTests
{
    [Fact]
    public void Parses_message_in_the_exact_format_sent_by_the_flask_service()
    {
        // Python: datetime.now(timezone.utc).isoformat() => microseconds + "+00:00"
        var id = Guid.NewGuid();
        Assert.True(VoteMessage.TryParse(TestData.Message(id, "b"), out var msg, out _));
        Assert.Equal(id, msg!.VoteId);
        Assert.Equal("b", msg.Option);
        Assert.Equal(new DateTimeOffset(2026, 11, 30, 10, 0, 0, TimeSpan.Zero).AddTicks(1234560), msg.CastAt);
    }

    [Theory]
    [InlineData("not json")]
    [InlineData("null")]
    [InlineData("{}")]
    [InlineData("{\"vote_id\":\"00000000-0000-0000-0000-000000000000\",\"option\":\"a\",\"cast_at\":\"2026-11-30T10:00:00+00:00\"}")]
    [InlineData("{\"vote_id\":\"b3f1c8a2-5d0e-4c63-9a57-1e2f3a4b5c6d\",\"option\":\"c\",\"cast_at\":\"2026-11-30T10:00:00+00:00\"}")]
    [InlineData("{\"vote_id\":\"b3f1c8a2-5d0e-4c63-9a57-1e2f3a4b5c6d\",\"option\":\"a\"}")]
    [InlineData("{\"vote_id\":\"not-a-guid\",\"option\":\"a\",\"cast_at\":\"2026-11-30T10:00:00+00:00\"}")]
    public void Rejects_invalid_messages_without_throwing(string raw)
    {
        Assert.False(VoteMessage.TryParse(raw, out var msg, out var error));
        Assert.Null(msg);
        Assert.False(string.IsNullOrEmpty(error));
    }
}
