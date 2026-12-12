<?php

namespace Tests\Unit;

use App\Models\User;
use Carbon\Carbon;
use Illuminate\Auth\TokenGuard;
use Illuminate\Contracts\Auth\UserProvider;
use Illuminate\Http\Request;
use PHPUnit\Framework\Attributes\DataProvider;
use Tests\TestCase;

class FrameworkSecurityUpgradeTest extends TestCase
{
    protected function tearDown(): void
    {
        Carbon::setTestNow();
        parent::tearDown();
    }

    public static function accountDates(): array
    {
        return [
            'less than one day' => ['2026-12-11 06:00:00', 0],
            'past fractional days' => ['2026-12-08 18:00:00', 2],
            'future imported timestamp' => ['2026-12-14 06:00:00', 2],
        ];
    }

    #[DataProvider('accountDates')]
    public function test_password_age_keeps_absolute_whole_day_semantics(string $createdAt, int $expected): void
    {
        Carbon::setTestNow(Carbon::parse('2026-12-11 12:00:00'));
        $user = new User;
        $user->created_at = Carbon::parse($createdAt);

        $this->assertSame($expected, $user->getPasswordAge());
    }

    public function test_pdf_configuration_keeps_remote_code_off_and_embedded_images_available(): void
    {
        $this->assertFalse(config('dompdf.options.enable_remote'));
        $this->assertFalse(config('dompdf.options.enable_php'));
        $this->assertFalse(config('dompdf.options.enable_javascript'));
        $this->assertArrayHasKey('data://', config('dompdf.options.allowed_protocols'));
    }

    public static function invalidApiTokens(): array
    {
        return [
            'array credential' => [['unexpected-token']],
            'integer credential' => [123],
            'boolean credential' => [true],
        ];
    }

    #[DataProvider('invalidApiTokens')]
    public function test_token_guard_rejects_non_string_credentials_without_querying_users(mixed $token): void
    {
        $provider = $this->createMock(UserProvider::class);
        $provider->expects($this->never())->method('retrieveByCredentials');
        $guard = new TokenGuard($provider, Request::create('/api/qa-token-check', 'GET', ['api_token' => $token]));

        $this->assertNull($guard->user());
        $this->assertFalse($guard->validate(['api_token' => $token]));
    }

    public function test_token_guard_still_retrieves_a_valid_string_credential(): void
    {
        $user = new User;
        $user->id = 42;
        $provider = $this->createMock(UserProvider::class);
        $provider->expects($this->once())->method('retrieveByCredentials')
            ->with(['api_token' => 'synthetic-valid-token'])->willReturn($user);
        $guard = new TokenGuard($provider, Request::create('/api/qa-token-check', 'GET', ['api_token' => 'synthetic-valid-token']));

        $this->assertSame($user, $guard->user());
    }
}
