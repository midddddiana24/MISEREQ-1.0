<?php

require __DIR__.'/../vendor/autoload.php';
$app = require __DIR__.'/../bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

use App\Models\User;
use Illuminate\Support\Facades\DB;

$count = max(1, min(30, (int) ($argv[1] ?? 15)));
$now = now();

for ($index = 1; $index <= $count; $index++) {
    $suffix = str_pad((string) $index, 2, '0', STR_PAD_LEFT);
    $user = User::updateOrCreate(
        ['email' => "load.user.{$suffix}@example.test"],
        [
            'first_name' => 'Load',
            'last_name' => "User {$suffix}",
            'office' => 'MIS Load Test',
            'username' => "load_user_{$suffix}",
            'password' => bcrypt('LoadPass123!'),
            'role' => 'user',
            'is_admin' => false,
            'is_active' => true,
            'email_verified_at' => $now,
        ]
    );

    DB::table('users')->where('id', $user->id)->update([
        'role' => 'user',
        'is_admin' => false,
        'is_active' => true,
        'email_verified_at' => $now,
        'failed_login_attempts' => 0,
        'locked_until' => null,
        'must_change_password' => false,
        'google2fa_secret' => null,
        'two_factor_recovery_code' => null,
        'two_fa_enabled_at' => null,
    ]);
}

fwrite(STDOUT, "load_accounts_ready={$count}\n");
