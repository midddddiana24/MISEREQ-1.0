<?php

namespace App\Mail\Transport;

use Illuminate\Http\Client\ConnectionException;
use Illuminate\Http\Client\Factory;
use Symfony\Component\Mailer\Exception\TransportException;
use Symfony\Component\Mailer\SentMessage;
use Symfony\Component\Mailer\Transport\AbstractTransport;
use Symfony\Component\Mime\Header\Headers;
use Symfony\Component\Mime\Message;

final class GmailApiTransport extends AbstractTransport
{
    private ?string $accessToken = null;

    private int $expiresAt = 0;

    public function __construct(private Factory $http, private array $config)
    {
        parent::__construct();
    }

    public function __toString(): string
    {
        return 'gmail-api';
    }

    protected function doSend(SentMessage $message): void
    {
        $token = $this->token();
        $raw = $message->toString();
        $original = $message->getOriginalMessage();

        // Symfony strips Bcc from wire MIME. Gmail derives recipients from MIME,
        // so restore envelope-only recipients for Google to handle as Bcc.
        if ($original instanceof Message) {
            $visible = [];
            foreach (['To', 'Cc'] as $name) {
                foreach ($original->getHeaders()->get($name)?->getBody() ?? [] as $address) {
                    $visible[] = strtolower($address->getAddress());
                }
            }
            $hidden = array_filter($message->getEnvelope()->getRecipients(),
                fn ($address) => ! in_array(strtolower($address->getAddress()), $visible, true));
            if ($hidden) {
                $headers = new Headers;
                $headers->addMailboxListHeader('Bcc', array_values($hidden));
                $raw = $headers->toString().$raw;
            }
        }

        try {
            // Do not retry a send automatically: an ambiguous timeout may have delivered it.
            $response = $this->http->withToken($token)->acceptJson()->timeout(20)->connectTimeout(10)
                ->post('https://gmail.googleapis.com/gmail/v1/users/me/messages/send', [
                    'raw' => rtrim(strtr(base64_encode($raw), '+/', '-_'), '='),
                ]);
        } catch (ConnectionException) {
            throw new TransportException('Gmail API connection failed. Delivery is uncertain; check Sent mail before retrying.');
        }

        if (! $response->successful() || ! is_string($response->json('id'))) {
            throw new TransportException('Gmail API send failed (HTTP '.$response->status().'). Check sender authorization, quota, and Gmail API access.');
        }
        $message->setMessageId($response->json('id'));
    }

    private function token(): string
    {
        if ($this->accessToken !== null && time() < $this->expiresAt) {
            return $this->accessToken;
        }
        foreach (['client_id', 'client_secret', 'refresh_token'] as $key) {
            if (empty($this->config[$key])) {
                throw new TransportException('Gmail API credentials are incomplete. Set GMAIL_CLIENT_ID, GMAIL_CLIENT_SECRET, and GMAIL_REFRESH_TOKEN.');
            }
        }
        try {
            $response = $this->http->asForm()->acceptJson()->timeout(20)->connectTimeout(10)
                ->post('https://oauth2.googleapis.com/token', [
                    'grant_type' => 'refresh_token',
                    'client_id' => $this->config['client_id'],
                    'client_secret' => $this->config['client_secret'],
                    'refresh_token' => $this->config['refresh_token'],
                ]);
        } catch (ConnectionException) {
            throw new TransportException('Could not reach Google OAuth. No email was sent.');
        }
        if (! $response->successful() || ! is_string($response->json('access_token')) || $response->json('access_token') === '') {
            throw new TransportException('Google OAuth refresh failed (HTTP '.$response->status().'). Check the OAuth client and reauthorize the sender if the refresh token expired or was revoked.');
        }
        $this->accessToken = $response->json('access_token');
        $this->expiresAt = time() + max(0, (int) $response->json('expires_in', 3600) - 60);

        return $this->accessToken;
    }
}
