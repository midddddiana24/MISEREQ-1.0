<?php
require __DIR__ . '/../vendor/autoload.php';
$app = require __DIR__ . '/../bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

use App\Models\User;
use Illuminate\Support\Facades\DB;

$now = now();

$requester = User::updateOrCreate(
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
        'email_verified_at' => $now,
    ]
);

$admin = User::updateOrCreate(
    ['email' => 'live.admin@test.local'],
    [
        'first_name' => 'Live',
        'middle_initial' => 'A',
        'last_name' => 'Admin',
        'office' => 'MIS Office',
        'username' => 'live_admin',
        'password' => bcrypt('AdminPass123!'),
        'role' => 'admin',
        'is_admin' => true,
        'is_active' => true,
        'email_verified_at' => $now,
    ]
);

DB::table('users')->where('id', $requester->id)->update(['role' => 'user', 'is_admin' => false, 'is_active' => true, 'email_verified_at' => $now]);
DB::table('users')->where('id', $admin->id)->update(['role' => 'admin', 'is_admin' => true, 'is_active' => true, 'email_verified_at' => $now]);

fwrite(STDOUT, "requester_id={$requester->id}\nadmin_id={$admin->id}\n");
