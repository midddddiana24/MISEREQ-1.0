<?php

namespace Tests\Unit;

use App\Jobs\GeneratePdfJob;
use App\Models\ServiceRequest;
use App\Observers\ServiceRequestObserver;
use Illuminate\Database\Eloquent\Relations\HasMany;
use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\Bus;
use Mockery;
use Tests\TestCase;

class PdfPregenerationSettingTest extends TestCase
{
    public function test_setting_controls_pdf_warming_on_creation_and_updates(): void
    {
        Auth::shouldReceive('id')->andReturn(null);

        foreach ([true, false] as $enabled) {
            foreach (['created', 'updated'] as $event) {
                Bus::fake();
                config(['queue.pregenerate_pdfs' => $enabled]);
                $request = Mockery::mock(ServiceRequest::class)->makePartial();
                $request->id = 42;
                $request->status = 'pending';

                if ($event === 'created') {
                    $logs = Mockery::mock(HasMany::class);
                    $logs->shouldReceive('create')->once()->with(Mockery::on(
                        fn ($data) => $data['status'] === 'pending' && $data['remarks'] === 'Request created'
                    ))->andReturn(new ServiceRequest);
                    $request->shouldReceive('statusLogs')->once()->andReturn($logs);
                }

                (new ServiceRequestObserver)->{$event}($request);

                if ($enabled) {
                    Bus::assertDispatchedTimes(GeneratePdfJob::class, 1);
                } else {
                    Bus::assertNotDispatched(GeneratePdfJob::class);
                }
            }
        }
    }
}
