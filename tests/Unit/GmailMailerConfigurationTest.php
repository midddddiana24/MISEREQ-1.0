<?php

namespace Tests\Unit;

use App\Mail\Transport\GmailApiTransport;
use Tests\TestCase;

class GmailMailerConfigurationTest extends TestCase
{
    public function test_laravel_resolves_gmail_transport_without_replacing_other_mailers(): void
    {
        $manager = $this->app->make('mail.manager');
        $this->assertInstanceOf(GmailApiTransport::class, $manager->mailer('gmail_api')->getSymfonyTransport());
        $this->assertSame('array', config('mail.default'));
        $this->assertSame('smtp', config('mail.mailers.smtp.transport'));
    }
}
