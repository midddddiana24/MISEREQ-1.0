<?php

namespace Tests\Unit;

use App\Rules\StrongPassword;
use PHPUnit\Framework\Attributes\DataProvider;
use Tests\TestCase;

class StrongPasswordTest extends TestCase
{
    #[DataProvider('passwordCases')]
    public function test_password_policy(string $password, bool $valid): void
    {
        $errors = [];
        (new StrongPassword)->validate('password', $password, function ($message) use (&$errors): void {
            $errors[] = $message;
        });

        $this->assertSame($valid, $errors === []);
    }

    public static function passwordCases(): array
    {
        return [
            'seven characters' => ['Abcd1!x', false],
            'eight characters' => ['Abcd12!x', true],
            'longer password' => ['Abcd1234!xyz', true],
            'missing uppercase' => ['abcd12!x', false],
            'missing lowercase' => ['ABCD12!X', false],
            'missing number' => ['Abcdef!x', false],
            'missing symbol' => ['Abcd123x', false],
            'two repeated characters' => ['Aabc11!x', true],
            'three repeated characters' => ['Abc111!x', false],
            'space is not a symbol' => ['Abcd12 x', false],
            'seven characters with emoji' => ['Abc1!😀x', false],
            'eight characters with emoji' => ['Abcd1!😀x', true],
            'three repeated unicode characters' => ['Ab1!éééx', false],
            'empty' => ['', false],
        ];
    }

    public function test_minimum_is_read_from_configuration(): void
    {
        config(['security.password.min_length' => 9]);
        $errors = [];
        (new StrongPassword)->validate('password', 'Abcd12!x', function ($message) use (&$errors): void {
            $errors[] = $message;
        });

        $this->assertSame(['The :attribute must be at least 9 characters long.'], $errors);
    }

    public function test_all_ascii_punctuation_is_accepted_as_a_symbol(): void
    {
        foreach (array_merge(range(33, 47), range(58, 64), range(91, 96), range(123, 126)) as $code) {
            $errors = [];
            (new StrongPassword)->validate('password', 'Abcd12'.chr($code).'x', function ($message) use (&$errors): void {
                $errors[] = $message;
            });
            $this->assertSame([], $errors, 'Punctuation code '.$code.' was rejected.');
        }
    }
}
