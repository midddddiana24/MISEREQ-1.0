<?php
require __DIR__ . '/../vendor/autoload.php';
$app = require __DIR__ . '/../bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

use App\Models\User;
use Illuminate\Support\Facades\DB;

$now = now();

$requester = User::updateOrCreate(
    ['email' => 'blackbox.requester@example.com'],
    [
        'first_name' => 'Blackbox',
        'middle_initial' => 'R',
        'last_name' => 'Requester',
        'office' => 'MIS Office',
        'username' => 'blackbox_requester',
        'password' => bcrypt('RequesterPass123!'),
        'role' => 'user',
        'is_admin' => false,
        'is_active' => true,
        'email_verified_at' => $now,
        'last_login_at' => null,
    ]
);

$requesterB = User::updateOrCreate(
    ['email' => 'blackbox.requester.b@example.com'],
    [
        'first_name' => 'Blackbox',
        'middle_initial' => 'B',
        'last_name' => 'Requester',
        'office' => 'Library',
        'username' => 'blackbox_requester_b',
        'password' => bcrypt('RequesterBPass123!'),
        'role' => 'user',
        'is_admin' => false,
        'is_active' => true,
        'email_verified_at' => $now,
        'last_login_at' => null,
    ]
);

$admin = User::updateOrCreate(
    ['email' => 'blackbox.admin@example.com'],
    [
        'first_name' => 'Blackbox',
        'middle_initial' => 'A',
        'last_name' => 'Admin',
        'office' => 'MIS Office',
        'username' => 'blackbox_admin',
        'password' => bcrypt('AdminPass123!'),
        'role' => 'admin',
        'is_admin' => true,
        'is_active' => true,
        'email_verified_at' => $now,
        'last_login_at' => null,
    ]
);

DB::table('users')->where('id', $requester->id)->update([
    'role' => 'user', 'is_admin' => false, 'is_active' => true, 'email_verified_at' => $now,
    'failed_login_attempts' => 0, 'locked_until' => null, 'must_change_password' => false,
    'google2fa_secret' => null, 'two_factor_recovery_code' => null, 'two_fa_enabled_at' => null,
]);
DB::table('users')->where('id', $requesterB->id)->update([
    'role' => 'user', 'is_admin' => false, 'is_active' => true, 'email_verified_at' => $now,
    'failed_login_attempts' => 0, 'locked_until' => null, 'must_change_password' => false,
    'google2fa_secret' => null, 'two_factor_recovery_code' => null, 'two_fa_enabled_at' => null,
]);
DB::table('users')->where('id', $admin->id)->update(['role' => 'admin', 'is_admin' => true, 'is_active' => true, 'email_verified_at' => $now]);

fwrite(STDOUT, "requester_id={$requester->id}\nadmin_id={$admin->id}\n");
fwrite(STDOUT, "requester_b_id={$requesterB->id}\n");
