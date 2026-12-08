<?php

require __DIR__.'/../vendor/autoload.php';
$app = require __DIR__.'/../bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();

use Illuminate\Support\Facades\DB;

$failures = DB::table('failed_jobs')
    ->orderByDesc('id')
    ->limit(10)
    ->get(['id', 'failed_at', 'exception'])
    ->map(static function ($row): array {
        $firstLine = strtok((string) $row->exception, "\n");

        return [
            'id' => $row->id,
            'failed_at' => (string) $row->failed_at,
            'exception' => $firstLine,
        ];
    });

echo json_encode([
    'app_key_configured' => (bool) config('app.key'),
    'queue_connection' => config('queue.default'),
    'database_queue_name' => config('queue.connections.database.queue'),
    'mail_driver' => config('mail.default'),
    'queued_by_name' => DB::table('jobs')->selectRaw('queue, COUNT(*) AS total')->groupBy('queue')->pluck('total', 'queue'),
    'failed_total' => DB::table('failed_jobs')->count(),
    'latest_failures' => $failures,
], JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES).PHP_EOL;
