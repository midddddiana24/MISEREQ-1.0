<?php

namespace Tests\Feature;

use App\Http\Middleware\CheckSessionValidity;
use App\Models\PasswordHistory;
use Illuminate\Foundation\Testing\DatabaseTransactions;
use Illuminate\Support\Facades\Hash;
use Illuminate\Support\Facades\Mail;
use Illuminate\Support\Facades\Password;
use Illuminate\Support\Facades\Queue;
use PHPUnit\Framework\Attributes\DataProvider;
use Tests\TestCase;

class EightCharacterPasswordTest extends TestCase
{
    use DatabaseTransactions;

    protected function setUp(): void
    {
        parent::setUp();
        Mail::fake();
        Queue::fake();
        $this->withoutMiddleware(CheckSessionValidity::class);
    }

    public static function passwordRoutes(): array
    {
        return [
            'settings' => ['POST', '/user/settings/password', false],
            'security alias' => ['POST', '/user/password', false],
            'framework update' => ['PUT', '/password', false],
            'required change' => ['PUT', '/password/required', true],
        ];
    }

    #[DataProvider('passwordRoutes')]
    public function test_eight_character_password_can_be_set(string $method, string $uri, bool $required): void
    {
        $user = $this->createUser(['must_change_password' => $required]);
        $this->actingAs($user)->withSession(['2fa_verified' => true])->call($method, $uri, [
            'current_password' => 'StrongTestPassword!2026',
            'password' => 'Abcd12!x',
            'password_confirmation' => 'Abcd12!x',
        ])->assertRedirect()->assertSessionHasNoErrors();

        $this->assertTrue(Hash::check('Abcd12!x', $user->fresh()->password));
        $this->assertFalse($user->fresh()->must_change_password);
        $this->assertDatabaseHas('password_history', ['user_id' => $user->id]);
    }

    #[DataProvider('passwordRoutes')]
    public function test_seven_characters_and_mismatched_confirmation_do_not_change_the_hash(string $method, string $uri, bool $required): void
    {
        $user = $this->createUser(['must_change_password' => $required]);
        foreach ([['Abcd1!x', 'Abcd1!x'], ['Abcd12!x', 'Different1!']] as [$password, $confirmation]) {
            $this->actingAs($user)->withSession(['2fa_verified' => true])->call($method, $uri, [
                'current_password' => 'StrongTestPassword!2026',
                'password' => $password,
                'password_confirmation' => $confirmation,
            ])->assertSessionHasErrors('password');
            $this->assertTrue(Hash::check('StrongTestPassword!2026', $user->fresh()->password));
        }
    }

    public function test_reset_token_accepts_eight_characters_and_cannot_be_reused(): void
    {
        $user = $this->createUser();
        $token = Password::createToken($user);
        $data = ['email' => $user->email, 'token' => $token, 'password' => 'Abcd12!x', 'password_confirmation' => 'Abcd12!x'];
        $this->post('/reset-password', $data)->assertRedirect(route('login'))->assertSessionHasNoErrors();
        $this->assertTrue(Hash::check('Abcd12!x', $user->fresh()->password));
        $this->post('/reset-password', array_merge($data, ['password' => 'Wxyz34!q', 'password_confirmation' => 'Wxyz34!q']))
            ->assertSessionHasErrors('email');
        $this->assertTrue(Hash::check('Abcd12!x', $user->fresh()->password));
    }

    public function test_eight_character_password_still_cannot_be_reused_from_history(): void
    {
        $user = $this->createUser();
        PasswordHistory::create(['user_id' => $user->id, 'password_hash' => Hash::make('Abcd12!x')]);
        $this->actingAs($user)->withSession(['2fa_verified' => true])->post('/user/settings/password', [
            'current_password' => 'StrongTestPassword!2026', 'password' => 'Abcd12!x', 'password_confirmation' => 'Abcd12!x',
        ])->assertSessionHasErrors('password');
        $this->assertTrue(Hash::check('StrongTestPassword!2026', $user->fresh()->password));
    }
}
