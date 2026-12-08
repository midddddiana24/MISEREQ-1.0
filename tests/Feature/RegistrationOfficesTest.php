<?php

namespace Tests\Feature;

use App\Models\User;
use Illuminate\Foundation\Testing\DatabaseTransactions;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\Mail;
use Illuminate\Support\Str;
use Tests\TestCase;

class RegistrationOfficesTest extends TestCase
{
    use DatabaseTransactions;

    public function test_registration_offers_all_campus_offices_with_codes_and_name_values(): void
    {
        $response = $this->get('/register')->assertOk();
        $offices = config('campus_offices');

        $this->assertIsArray($offices);
        $this->assertCount(34, $offices);
        $this->assertCount(34, array_unique($offices));
        $this->assertSame('Campus Admin Office', $offices['ECA']);
        $this->assertSame('National Services Program', $offices['NSTP']);

        foreach ($offices as $code => $name) {
            $response->assertSee('value="'.e($name).'"', false)
                ->assertSee(e($name.' ('.$code.')'), false);
        }

        $response->assertDontSee('College of Engineering');
    }

    public function test_official_names_are_saved_without_the_display_code(): void
    {
        Mail::fake();

        foreach (["Registrar's Office", 'Cashier/Budget/Accounting Office', 'National Services Program'] as $office) {
            Auth::logout();
            $details = $this->registrationDetails($office);
            $this->post('/register', $details)->assertRedirect('/dashboard')->assertSessionHasNoErrors();
            $this->assertDatabaseHas('users', ['email' => $details['email'], 'office' => $office]);
        }
    }

    public function test_unknown_empty_and_code_only_offices_are_rejected_without_creating_accounts(): void
    {
        Mail::fake();

        foreach (['Invented Office', '', 'MIS'] as $office) {
            $details = $this->registrationDetails($office);
            $this->post('/register', $details)->assertSessionHasErrors('office');
            $this->assertDatabaseMissing('users', ['email' => $details['email']]);
        }
    }

    public function test_valid_office_is_retained_after_an_unrelated_validation_error(): void
    {
        $details = $this->registrationDetails('Library Services');
        $details['email'] = 'invalid-email';
        $this->from('/register')->post('/register', $details)->assertRedirect('/register')
            ->assertSessionHasErrors('email')->assertSessionDoesntHaveErrors('office');

        $response = $this->get('/register')->assertOk();
        $this->assertMatchesRegularExpression('/value="Library Services"\s+selected/', $response->getContent());
    }

    public function test_existing_office_values_are_preserved(): void
    {
        $user = $this->createUser(['office' => 'Legacy Custom Office']);
        $this->get('/register')->assertOk();
        $this->assertSame('Legacy Custom Office', User::findOrFail($user->id)->office);
    }

    private function registrationDetails(string $office): array
    {
        $suffix = Str::lower(Str::random(12));

        return [
            'first_name' => 'Campus',
            'last_name' => 'Requester',
            'office' => $office,
            'email' => "campus_{$suffix}@example.test",
            'username' => "campus_{$suffix}",
            'password' => 'CampusRequester!2026',
            'password_confirmation' => 'CampusRequester!2026',
        ];
    }
}
