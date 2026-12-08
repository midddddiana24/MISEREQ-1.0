<?php

require __DIR__ . '/../vendor/autoload.php';

$app = require __DIR__ . '/../bootstrap/app.php';
$kernel = $app->make(Illuminate\Contracts\Console\Kernel::class);
$kernel->bootstrap();

use App\Models\ServiceRequest;

$before = ServiceRequest::where('property_no', 'like', 'CONC-%')->count();
echo "before_cleanup={$before}\n";

ServiceRequest::where('property_no', 'like', 'CONC-%')->delete();

$after = ServiceRequest::where('property_no', 'like', 'CONC-%')->count();
echo "after_cleanup={$after}\n";
