<?php

declare(strict_types=1);

require __DIR__ . '/../vendor/autoload.php';

$app = require __DIR__ . '/../bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

use App\Models\User;
use Illuminate\Support\Facades\DB;

$baseUrl = 'http://127.0.0.1:8000';
$testUsername = 'live_requester';
$testPassword = 'RequesterPass123!';
$attempts = 18;
$markerPrefix = 'CONC-';

function requestJson(string $method, string $url, array $data = [], string $cookieHeader = '', ?string $csrfToken = null, bool $includeHeader = false): array
{
    $ch = curl_init($url);
    $headerLines = [];

    if ($cookieHeader !== '') {
        $headerLines[] = 'Cookie: ' . $cookieHeader;
    }

    if ($csrfToken !== null) {
        $headerLines[] = 'X-XSRF-TOKEN: ' . $csrfToken;
    }

    if ($method === 'POST') {
        curl_setopt($ch, CURLOPT_POST, true);
        curl_setopt($ch, CURLOPT_POSTFIELDS, http_build_query($data));
        $headerLines[] = 'Content-Type: application/x-www-form-urlencoded';
    }

    if ($method !== 'GET' && $method !== 'POST') {
        curl_setopt($ch, CURLOPT_CUSTOMREQUEST, $method);
        if ($data !== []) {
            curl_setopt($ch, CURLOPT_POSTFIELDS, http_build_query($data));
        }
    }

    curl_setopt_array($ch, [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_FOLLOWLOCATION => false,
        CURLOPT_TIMEOUT => 30,
        CURLOPT_HEADER => $includeHeader,
        CURLOPT_HTTPHEADER => $headerLines,
        CURLOPT_SSL_VERIFYPEER => false,
        CURLOPT_SSL_VERIFYHOST => false,
    ]);

    $raw = (string) curl_exec($ch);
    $httpCode = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);
    $headerSize = (int) curl_getinfo($ch, CURLINFO_HEADER_SIZE);
    curl_close($ch);

    if (! $includeHeader) {
        return ['code' => $httpCode, 'body' => $raw];
    }

    $headerBlock = substr($raw, 0, $headerSize);
    $body = substr($raw, $headerSize);

    return ['code' => $httpCode, 'headers' => $headerBlock, 'body' => $body];
}

function extractCsrf(string $html): string
{
    if (preg_match('/name="_token"[^>]*value="([^"]+)"/i', $html, $match)) {
        return $match[1];
    }

    if (preg_match('/name="_token"[^>]*value="([^"]+)"/is', $html, $match)) {
        return $match[1];
    }

    throw new RuntimeException('CSRF token not found in page output.');
}

function extractSessionCookie(string $headers): string
{
    $cookies = [];

    foreach (['XSRF-TOKEN', 'mis_service_request_session_v2'] as $name) {
        if (preg_match('/Set-Cookie:\s*' . preg_quote($name, '/') . '=([^;]+)/i', $headers, $match)) {
            $cookies[] = $name . '=' . trim($match[1]);
        }
    }

    if ($cookies !== []) {
        return implode('; ', $cookies);
    }

    throw new RuntimeException('Session cookies not found in login response.');
}

function extractXsrfToken(string $headers): string
{
    if (preg_match('/Set-Cookie:\s*XSRF-TOKEN=([^;]+)/i', $headers, $match)) {
        return trim($match[1]);
    }

    throw new RuntimeException('XSRF token cookie not found in login response.');
}

function extractRequestId(string $location): ?int
{
    if (preg_match('#/requests/(\d+)#', $location, $match)) {
        return (int) $match[1];
    }

    return null;
}

function ensureRequesterExists(): void
{
    User::updateOrCreate(
        ['email' => 'live.requester@test.local'],
        [
            'first_name' => 'Live',
            'middle_initial' => 'R',
            'last_name' => 'Requester',
            'office' => 'MIS Office',
            'username' => 'live_requester',
            'password' => bcrypt('RequesterPass123!'),
            'role' => 'user',
            'is_admin' => false,
            'is_active' => true,
            'email_verified_at' => now(),
        ]
    );
}

fwrite(STDOUT, "=== Concurrency sanity test starting ===\n");
ensureRequesterExists();

$loginPage = requestJson('GET', $baseUrl . '/login');
$loginToken = extractCsrf($loginPage['body']);
$loginResponse = requestJson('POST', $baseUrl . '/login', [
    'username' => $testUsername,
    'password' => $testPassword,
    '_token' => $loginToken,
    'remember' => '1',
], '', null, true);

if ($loginResponse['code'] < 200 || $loginResponse['code'] >= 400) {
    fwrite(STDERR, "Login failed with HTTP {$loginResponse['code']}\n");
    fwrite(STDERR, $loginResponse['body']);
    exit(1);
}

$sessionCookie = extractSessionCookie((string) $loginResponse['headers']);
$xsrfToken = extractXsrfToken((string) $loginResponse['headers']);

$createPage = requestJson('GET', $baseUrl . '/requests/create', [], $sessionCookie, $xsrfToken, false);
if ($createPage['code'] >= 400) {
    fwrite(STDERR, "Create page not accessible: HTTP {$createPage['code']}\n");
    exit(1);
}

$createToken = extractCsrf($createPage['body']);

$multiHandle = curl_multi_init();
$requests = [];

for ($i = 0; $i < $attempts; $i++) {
    $propertyNo = $markerPrefix . date('YmdHis') . '-' . sprintf('%02d', $i);
    $description = 'Concurrency sanity check request #' . ($i + 1);

    $postData = [
        '_token' => $createToken,
        'requester_name' => 'Concurrency Test User',
        'requester_office' => 'MIS Office',
        'services' => ['troubleshoot_pc'],
        'services[]' => 'troubleshoot_pc',
        'description' => $description,
        'property_no' => $propertyNo,
        'date_of_request' => date('Y-m-d'),
        'time_of_request' => date('H:i'),
    ];

    $ch = curl_init($baseUrl . '/requests');
    curl_setopt_array($ch, [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_POST => true,
        CURLOPT_POSTFIELDS => http_build_query($postData),
        CURLOPT_HEADER => true,
        CURLOPT_NOBODY => false,
        CURLOPT_FOLLOWLOCATION => false,
        CURLOPT_TIMEOUT => 45,
        CURLOPT_HTTPHEADER => [
            'Cookie: ' . $sessionCookie,
            'X-XSRF-TOKEN: ' . $xsrfToken,
            'Content-Type: application/x-www-form-urlencoded',
        ],
    ]);

    curl_multi_add_handle($multiHandle, $ch);
    $requests[(string) $i] = ['ch' => $ch, 'property_no' => $propertyNo];
}

$stillRunning = null;
do {
    $status = curl_multi_exec($multiHandle, $stillRunning);
} while ($status === CURLM_CALL_MULTI_PERFORM || $stillRunning > 0);

$createdIds = [];
$statuses = [];
$redirectLocations = [];

foreach ($requests as $index => $meta) {
    $result = curl_multi_getcontent($meta['ch']);
    $httpCode = curl_getinfo($meta['ch'], CURLINFO_HTTP_CODE);
    $headerSize = curl_getinfo($meta['ch'], CURLINFO_HEADER_SIZE);
    $headers = substr($result, 0, $headerSize);
    $body = substr($result, $headerSize);

    $location = null;
    if (preg_match('/^Location:\s*(.+)$/mi', $headers, $match)) {
        $location = trim($match[1]);
    }

    $statuses[$index] = $httpCode;
    $redirectLocations[$index] = $location;

    if ($location !== null && ($id = extractRequestId($location)) !== null) {
        $createdIds[] = $id;
    }

    curl_multi_remove_handle($multiHandle, $meta['ch']);
    curl_close($meta['ch']);
}

curl_multi_close($multiHandle);

$createdIds = array_values(array_unique(array_filter($createdIds)));
$serviceRequestRows = DB::table('service_requests')->whereIn('id', $createdIds)->get(['id', 'control_number', 'property_no']);
$controlNumbers = $serviceRequestRows->pluck('control_number')->filter()->all();
$duplicates = array_diff_assoc($controlNumbers, array_unique($controlNumbers));

fwrite(STDOUT, "=== Concurrency test summary ===\n");
foreach ($statuses as $index => $status) {
    fwrite(STDOUT, "attempt " . ($index + 1) . " => HTTP {$status} => " . ($redirectLocations[$index] ?? 'no-location') . "\n");
}

fwrite(STDOUT, "success_count=" . count($createdIds) . "\n");
fwrite(STDOUT, "unique_control_numbers=" . count(array_unique($controlNumbers)) . "\n");
fwrite(STDOUT, "total_control_numbers=" . count($controlNumbers) . "\n");
if ($duplicates !== []) {
    fwrite(STDOUT, "duplicate_control_numbers=" . json_encode(array_values($duplicates)) . "\n");
}

if ($createdIds !== [] && count($createdIds) !== count(array_unique($createdIds))) {
    fwrite(STDERR, "Duplicate request IDs detected after simultaneous post attempts.\n");
    exit(1);
}

if (count($controlNumbers) !== count(array_unique($controlNumbers))) {
    fwrite(STDERR, "Duplicate control numbers detected during the concurrent creation test.\n");
    exit(1);
}

if ($createdIds !== []) {
    DB::table('service_requests')->whereIn('id', $createdIds)->delete();
    fwrite(STDOUT, "cleaned_up_rows=" . count($createdIds) . "\n");
} else {
    fwrite(STDOUT, "cleaned_up_rows=0\n");
}

fwrite(STDOUT, "=== Concurrency sanity test passed ===\n");
exit(0);
