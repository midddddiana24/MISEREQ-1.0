<?php

namespace Tests\Unit;

use App\Mail\Transport\GmailApiTransport;
use Illuminate\Http\Client\Factory;
use PHPUnit\Framework\TestCase;
use Symfony\Component\Mailer\Exception\TransportException;
use Symfony\Component\Mime\Email;

class GmailApiTransportTest extends TestCase
{
    private function config(): array
    {
        return ['client_id' => 'test-client', 'client_secret' => 'test-secret', 'refresh_token' => 'test-refresh'];
    }

    private function email(): Email
    {
        return (new Email)->from('sender@gmail.com')->to('recipient@example.test')
            ->bcc('hidden@example.test')->replyTo('support@example.test')
            ->subject('Test message')->text('Test body')->attach('attachment data', 'test.txt');
    }

    public function test_mime_recipients_attachments_and_access_token_reuse(): void
    {
        $http = new Factory;
        $http->preventStrayRequests();
        $http->fake([
            'oauth2.googleapis.com/token' => Factory::response(['access_token' => 'test-access', 'expires_in' => 3600]),
            'gmail.googleapis.com/*' => Factory::response(['id' => 'google-message-id']),
        ]);
        $transport = new GmailApiTransport($http, $this->config());
        $this->assertSame('google-message-id', $transport->send($this->email())->getMessageId());
        $transport->send($this->email());
        $http->assertSentCount(3);
        $http->assertSent(function ($request) {
            if (! str_contains($request->url(), '/messages/send')) {
                return false;
            }
            $raw = base64_decode(strtr($request['raw'], '-_', '+/'));

            return $request->hasHeader('Authorization', 'Bearer test-access')
                && str_contains($raw, 'Bcc: hidden@example.test')
                && str_contains($raw, 'To: recipient@example.test')
                && str_contains($raw, 'Reply-To: support@example.test')
                && str_contains($raw, 'test.txt');
        });
    }

    public function test_incomplete_credentials_fail_without_network(): void
    {
        $http = new Factory;
        $http->fake();
        try {
            (new GmailApiTransport($http, []))->send($this->email());
            $this->fail('Missing credentials should fail.');
        } catch (TransportException $error) {
            $this->assertStringContainsString('credentials are incomplete', $error->getMessage());
        }
        $http->assertNothingSent();
    }

    public function test_refresh_failure_does_not_send_or_expose_google_response(): void
    {
        $http = new Factory;
        $http->preventStrayRequests();
        $http->fake(['oauth2.googleapis.com/token' => Factory::response(['error' => 'test-secret'], 400)]);
        try {
            (new GmailApiTransport($http, $this->config()))->send($this->email());
            $this->fail('Rejected refresh should fail.');
        } catch (TransportException $error) {
            $this->assertStringContainsString('OAuth refresh failed', $error->getMessage());
            $this->assertStringNotContainsString('test-secret', $error->getMessage());
        }
        $http->assertSentCount(1);
    }

    public function test_rejected_message_is_not_retried_or_reported_as_delivered(): void
    {
        $http = new Factory;
        $http->preventStrayRequests();
        $http->fake([
            'oauth2.googleapis.com/token' => Factory::response(['access_token' => 'test-access']),
            'gmail.googleapis.com/*' => Factory::response(['error' => 'test-secret'], 403),
        ]);
        try {
            (new GmailApiTransport($http, $this->config()))->send($this->email());
            $this->fail('Rejected send should fail.');
        } catch (TransportException $error) {
            $this->assertStringContainsString('HTTP 403', $error->getMessage());
            $this->assertStringNotContainsString('test-secret', $error->getMessage());
        }
        $http->assertSentCount(2);
    }
}
